import streamlit as st
from chatbot_backend import chatbot, retrieve_all_threads
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
import uuid
import time

# Page configuration
st.set_page_config(
    page_title="Personal Chatbot",
    page_icon="👻",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 15px;
        margin-bottom: 2rem;
        box-shadow: 0 8px 25px rgba(0,0,0,0.15);
    }
    

    .welcome-container {
        # background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        padding: 2rem;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }

    .footer {
        text-align: center;
        margin-top: 2rem;
        padding: 1rem;
        background: #303040;
        border-radius: 8px;
        color: #ffffff;
    }
</style>
""", unsafe_allow_html=True)

# =========================== Utilities ===========================
def generate_thread_id():
    return uuid.uuid4()

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state["thread_id"] = thread_id
    add_thread(thread_id)
    st.session_state["message_history"] = []
    st.session_state["show_welcome"] = False
    st.rerun()

def add_thread(thread_id):
    if thread_id not in st.session_state["chat_threads"]:
        st.session_state["chat_threads"].append(thread_id)

def load_conversation(thread_id):
    state = chatbot.get_state(config={"configurable": {"thread_id": thread_id}})
    return state.values.get("messages", [])

def format_thread_name(thread_id):
    """Create a user-friendly name for thread display"""
    # Check if this thread has any messages
    state = chatbot.get_state(config={"configurable": {"thread_id": thread_id}})
    messages = state.values.get("messages", [])
    
    # Filter for human messages to get the first user query
    human_messages = [msg for msg in messages if isinstance(msg, HumanMessage)]
    
    if human_messages:
        # Use first user message as thread title (truncated)
        first_query = human_messages[0].content
        # Clean and truncate the query for display
        title = first_query.strip()[:30]
        if len(first_query) > 30:
            title += "..."
        return title
    else:
        # No messages yet - show "New Chat"
        return "New Chat"


# ======================= Session Initialization ===================
if "message_history" not in st.session_state:
    st.session_state["message_history"] = []

if "thread_id" not in st.session_state:
    st.session_state["thread_id"] = generate_thread_id()

if "chat_threads" not in st.session_state:
    st.session_state["chat_threads"] = retrieve_all_threads()

if "show_welcome" not in st.session_state:
    st.session_state["show_welcome"] = True

add_thread(st.session_state["thread_id"])


# Header
st.markdown("""
<div class="main-header">
    <h1>🎃 Personal AI Chatbot</h1>
    <p>Powered by LangGraph • Groq API • Created by Abhay Kumar</p>
</div>
""", unsafe_allow_html=True)


# ============================ Sidebar ============================
with st.sidebar:
    st.markdown("## Navigation")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("New Chat", use_container_width=True, type="primary"):
            reset_chat()
    
    with col2:
        if st.button("Clear Chat", use_container_width=True, type="secondary"):
            st.session_state["message_history"] = []
            st.session_state["show_welcome"] = True
            st.rerun()
    
    st.markdown("---")
    st.markdown("## Chat History")
    
    if st.session_state["chat_threads"]:
        # Create a container with fixed height for scrollable threads
        with st.container(height=250):
            for i, thread_id in enumerate(st.session_state["chat_threads"][::-1]):
                is_current = thread_id == st.session_state["thread_id"]
                status_icon = "☠️" if is_current else "🗿"
                button_label = f"{status_icon} {format_thread_name(thread_id)}"
                
                if st.button(button_label, key=f"thread_{i}", use_container_width=True, type="secondary" if is_current else "tertiary"):
                    if not is_current:
                        st.session_state["thread_id"] = thread_id
                        messages = load_conversation(thread_id)
                        
                        temp_messages = []
                        for msg in messages:
                            role = "user" if isinstance(msg, HumanMessage) else "assistant"
                            temp_messages.append({"role": role, "content": msg.content})
                        st.session_state["message_history"] = temp_messages
                        st.rerun()
    else:
        st.info("No conversations yet. Start a new chat!")
    
    st.markdown("---")
    st.markdown("### Available Tools")
    st.markdown("""
    **Web Search** — Real-time information  
    **Calculator** — Mathematical operations  
    **Stock Data** — Live market prices  
    **Memory** — Conversation context  
    """)

# Show enhanced welcome guide only when explicitly requested (clear chat) and no messages
if not st.session_state["message_history"] and st.session_state.get("show_welcome", True):
    st.markdown("""
    <div class="welcome-container">
        <h4>🎯 Get Started</h4>
        <p>Click <strong>"New Chat"</strong> in the sidebar to start conversation!</p>
    </div>
    """, unsafe_allow_html=True)

# Render chat history
for message in st.session_state["message_history"]:
    avatar = "🙋🏻‍♂️" if message["role"] == "user" else "👻"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

# Chat input
user_input = st.chat_input("Ask me anything ...")

if user_input:
    # Show user's message
    st.session_state["message_history"].append({"role": "user", "content": user_input})
    # Hide welcome guide when user starts chatting
    st.session_state["show_welcome"] = False
    with st.chat_message("user", avatar="🙋🏻‍♂️"):
        st.markdown(user_input)

    CONFIG = {
        "configurable": {"thread_id": st.session_state["thread_id"]},
        "metadata": {"thread_id": st.session_state["thread_id"]},
        "run_name": "chat_turn",
    }

    # Assistant streaming block with enhanced UI
    with st.chat_message("assistant", avatar="👻"):
        # Use a mutable holder so the generator can set/modify it
        status_holder = {"box": None}

        def ai_only_stream():
            for message_chunk, metadata in chatbot.stream(
                {"messages": [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode="messages",
            ):
                # Lazily create & update the SAME status container when any tool runs
                if isinstance(message_chunk, ToolMessage):
                    tool_name = getattr(message_chunk, "name", "tool")
                    if status_holder["box"] is None:
                        status_holder["box"] = st.status(
                            f"🔧 Using `{tool_name}` …", expanded=True
                        )
                    else:
                        status_holder["box"].update(
                            label=f"🔧 Using `{tool_name}` …",
                            state="running",
                            expanded=True,
                        )

                # Stream ONLY assistant tokens
                if isinstance(message_chunk, AIMessage):
                    yield message_chunk.content

        ai_message = st.write_stream(ai_only_stream())

        # Finalize only if a tool was actually used
        if status_holder["box"] is not None:
            status_holder["box"].update(
                label="✅ Tool finished", state="complete", expanded=False
            )

    # Save assistant message
    st.session_state["message_history"].append(
        {"role": "assistant", "content": ai_message}
    )
    
    # Rerun to refresh sidebar with updated thread name
    st.rerun()

# Footer
st.markdown("""
<div class="footer">
    <p><strong>Powered by</strong> LangGraph • Groq API • Streamlit</p>
    <p><strong>Enhanced with</strong> Web Search • Calculator • Stock Data • Persistent Memory</p>
</div>
""", unsafe_allow_html=True)