# Personal AI Chatbot Backend

from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_groq import ChatGroq
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import tool
from dotenv import load_dotenv
import sqlite3
import requests
import os

# Import Supabase checkpointer
from supabase_checkpointer import SupabaseCheckpointer

# Try to import fallback checkpointers
try:
    from langgraph.checkpoint.sqlite import SqliteSaver
    SQLITE_AVAILABLE = True
except ImportError:
    try:
        from langgraph.checkpoint.memory import MemorySaver
        SQLITE_AVAILABLE = False
    except ImportError:
        SQLITE_AVAILABLE = False

load_dotenv()

# -------------------
# 1. LLM Configuration
# -------------------

llm = ChatGroq(
    model="gemma2-9b-it",  # Using Gemma model for better tool support
    api_key=os.environ["GROQ_API_KEY"],
    temperature=0.1
)

# -------------------
# 2. Tools
# -------------------

search_tool = DuckDuckGoSearchRun(region="us-en")

@tool
def calculator(first_num, second_num, operation: str) -> dict:
    """
    Perform a basic arithmetic operation on two numbers. 
    This tool can handle any numeric inputs (integers, floats, or strings representing numbers).
    
    Args:
        first_num: The first number (can be int, float, or string)
        second_num: The second number (can be int, float, or string) 
        operation: The operation to perform - 'add', 'sub', 'mul', or 'div'
    
    Returns:
        A dictionary with the calculation result and details
    
    Examples:
        - calculator(5, 3, "add") → 5 + 3 = 8
        - calculator("10.5", "2.5", "mul") → 10.5 × 2.5 = 26.25
    """
    try:
        # Convert inputs to float to handle both string and number inputs
        first_num = float(first_num)
        second_num = float(second_num)
        
        if operation == "add":
            result = first_num + second_num
            op_symbol = "+"
        elif operation == "sub":
            result = first_num - second_num
            op_symbol = "-"
        elif operation == "mul":
            result = first_num * second_num
            op_symbol = "*"
        elif operation == "div":
            if second_num == 0:
                return {
                    "calculation": f"{first_num} ÷ {second_num}",
                    "error": "Division by zero is not allowed",
                    "status": "error"
                }
            result = first_num / second_num
            op_symbol = "÷"
        else:
            return {
                "error": f"Unsupported operation '{operation}'. Supported: add, sub, mul, div",
                "status": "error"
            }
        
        return {
            "calculation": f"{first_num} {op_symbol} {second_num} = {result}",
            "first_num": first_num,
            "second_num": second_num,
            "operation": operation,
            "result": result,
            "status": "success"
        }
    except (ValueError, TypeError) as e:
        return {
            "error": f"Invalid number format: {str(e)}",
            "status": "error"
        }
    except Exception as e:
        return {
            "error": f"Calculation error: {str(e)}",
            "status": "error"
        }


@tool
def get_stock_price(symbol: str) -> dict:
    """
    Fetch latest stock price for a given symbol (e.g. 'AAPL', 'TSLA') 
    using Alpha Vantage API.
    """
    try:
        url = f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey=BRHNOLCFY91PL03Q"
        r = requests.get(url)
        data = r.json()
        
        # Check if we got valid data
        if "Global Quote" in data:
            quote = data["Global Quote"]
            return {
                "symbol": symbol,
                "price": quote.get("05. price", "N/A"),
                "change": quote.get("09. change", "N/A"),
                "change_percent": quote.get("10. change percent", "N/A"),
                "status": "success"
            }
        else:
            return {
                "symbol": symbol,
                "error": "Could not fetch stock data. Please check the symbol.",
                "status": "error"
            }
    except Exception as e:
        return {
            "symbol": symbol,
            "error": f"Error fetching stock data: {str(e)}",
            "status": "error"
        }


tools = [search_tool, get_stock_price, calculator]
llm_with_tools = llm.bind_tools(tools)

# -------------------
# 3. State
# -------------------
class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

# -------------------
# 4. Nodes
# -------------------
def chat_node(state: ChatState):
    """LLM node that may answer or request a tool call."""
    messages = state["messages"]
    
    # Add system message if it's the first message
    if len(messages) == 1:
        from langchain_core.messages import SystemMessage
        system_msg = SystemMessage(content="""You are a helpful AI assistant. When users ask for:
        - Stock prices: Always use the get_stock_price tool
        - Calculations: Always use the calculator tool
        - Web searches: Always use the search_tool

        Always use tools when appropriate and provide clear responses.""")
        messages = [system_msg] + messages
    
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

tool_node = ToolNode(tools)

# -------------------
# 5. Checkpointer
# -------------------
def create_checkpointer():
    """Create the appropriate checkpointer based on available configuration."""
    
    # Try Supabase first (for production)
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_ANON_KEY")
    
    if supabase_url and supabase_key:
        try:
            print("🗄️ Using Supabase for persistent storage")
            return SupabaseCheckpointer(supabase_url, supabase_key)
        except Exception as e:
            print(f"❌ Supabase connection failed: {e}")
    
    # Fallback to SQLite (for local development)
    if SQLITE_AVAILABLE:
        try:
            print("🗄️ Using SQLite for local storage")
            conn = sqlite3.connect(database="chatbot.db", check_same_thread=False)
            return SqliteSaver(conn=conn)
        except Exception as e:
            print(f"❌ SQLite failed: {e}")
    
    # Final fallback to memory (temporary)
    if 'MemorySaver' in globals():
        print("⚠️ Using memory storage (conversations will be lost on restart)")
        return MemorySaver()
    
    print("❌ No storage available - conversations won't persist")
    return None

checkpointer = create_checkpointer()

# -------------------
# 6. Graph
# -------------------
graph = StateGraph(ChatState)
graph.add_node("chat_node", chat_node)
graph.add_node("tools", tool_node)

# Start with chat_node
graph.add_edge(START, "chat_node")

# From chat_node, either go to tools (if tool calls) or END (if no tool calls)
graph.add_conditional_edges("chat_node", tools_condition)

# After tools execute, go back to chat_node to generate final response
graph.add_edge("tools", "chat_node")

chatbot = graph.compile(checkpointer=checkpointer) if checkpointer else graph.compile()

# -------------------
# 7. Helper Functions
# -------------------
def retrieve_all_threads():
    """Retrieve all existing chat threads from the database"""
    if not checkpointer:
        return []  # Return empty list if no persistent storage available
    
    try:
        # For Supabase checkpointer
        if isinstance(checkpointer, SupabaseCheckpointer):
            checkpoints = checkpointer.list()
            return [cp["config"]["configurable"]["thread_id"] for cp in checkpoints]
        
        # For SQLite checkpointer
        elif hasattr(checkpointer, 'list'):
            all_threads = set()
            for checkpoint in checkpointer.list(None):
                all_threads.add(checkpoint.config["configurable"]["thread_id"])
            return list(all_threads)
        
        return []
    except Exception as e:
        print(f"Error retrieving threads: {e}")
        return []