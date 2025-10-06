# Supabase Checkpointer for LangGraph
import os
import json
from typing import Any, Dict, List, Optional, Tuple
from datetime import datetime
from supabase import create_client, Client
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage

def message_to_dict(message: BaseMessage) -> Dict[str, Any]:
    """Convert a message to a dictionary."""
    return {
        "type": message.__class__.__name__,
        "content": message.content,
        "additional_kwargs": getattr(message, "additional_kwargs", {}),
        "response_metadata": getattr(message, "response_metadata", {}),
    }

def messages_from_dict(messages_data: List[Dict[str, Any]]) -> List[BaseMessage]:
    """Convert a list of dictionaries to messages."""
    messages = []
    for msg_data in messages_data:
        msg_type = msg_data.get("type", "HumanMessage")
        content = msg_data.get("content", "")
        
        if msg_type == "HumanMessage":
            messages.append(HumanMessage(content=content))
        elif msg_type == "AIMessage":
            messages.append(AIMessage(content=content))
        elif msg_type == "ToolMessage":
            messages.append(ToolMessage(content=content, tool_call_id=msg_data.get("tool_call_id", "")))
        else:
            # Default to HumanMessage for unknown types
            messages.append(HumanMessage(content=content))
    
    return messages

class SupabaseCheckpointer:
    """LangGraph checkpointer using Supabase as the backend storage."""
    
    def __init__(self, supabase_url: str, supabase_key: str):
        self.client: Client = create_client(supabase_url, supabase_key)
        self.table_name = "chat_checkpoints"
        self._ensure_table_exists()
    
    def _ensure_table_exists(self):
        """Ensure the checkpoints table exists in Supabase."""
        # Note: Table should be created manually in Supabase dashboard
        # This is just for validation
        try:
            # Test if table exists by doing a simple query
            self.client.table(self.table_name).select("id").limit(1).execute()
            print("✅ Supabase table verified")
        except Exception as e:
            print(f"⚠️ Supabase table verification failed: {e}")
    
    def put(self, config: Dict[str, Any], checkpoint: Dict[str, Any]) -> None:
        """Store a checkpoint in Supabase."""
        try:
            thread_id = config.get("configurable", {}).get("thread_id")
            if not thread_id:
                return
            
            # Serialize messages for storage
            messages = checkpoint.get("messages", [])
            serialized_messages = []
            
            for msg in messages:
                if isinstance(msg, BaseMessage):
                    serialized_messages.append(message_to_dict(msg))
                else:
                    serialized_messages.append(msg)
            
            checkpoint_data = {
                "thread_id": str(thread_id),
                "messages": json.dumps(serialized_messages),
                "metadata": json.dumps(config.get("metadata", {})),
                "updated_at": datetime.utcnow().isoformat()
            }
            
            # Upsert the checkpoint
            result = self.client.table(self.table_name).upsert(
                checkpoint_data,
                on_conflict="thread_id"
            ).execute()
            
            print(f"✅ Saved conversation to Supabase: {thread_id[:8]}...")
            
        except Exception as e:
            print(f"❌ Error storing checkpoint: {e}")
    
    def get(self, config: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Retrieve a checkpoint from Supabase."""
        try:
            thread_id = config.get("configurable", {}).get("thread_id")
            if not thread_id:
                return None
            
            result = self.client.table(self.table_name).select("*").eq(
                "thread_id", str(thread_id)
            ).execute()
            
            if not result.data:
                return None
            
            data = result.data[0]
            messages_data = json.loads(data["messages"])
            
            # Deserialize messages
            messages = messages_from_dict(messages_data)
            
            print(f"✅ Loaded conversation from Supabase: {thread_id[:8]}...")
            
            return {
                "messages": messages,
                "metadata": json.loads(data.get("metadata", "{}"))
            }
            
        except Exception as e:
            print(f"❌ Error retrieving checkpoint: {e}")
            return None
    
    def list(self, config: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """List all checkpoints (thread IDs) from Supabase."""
        try:
            result = self.client.table(self.table_name).select("thread_id, updated_at").order("updated_at", desc=True).execute()
            
            checkpoints = []
            for row in result.data:
                checkpoints.append({
                    "config": {
                        "configurable": {
                            "thread_id": row["thread_id"]
                        }
                    }
                })
            
            print(f"✅ Found {len(checkpoints)} conversations in Supabase")
            return checkpoints
            
        except Exception as e:
            print(f"❌ Error listing checkpoints: {e}")
            return []
    
    def get_state(self, config: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Get the current state for a thread."""
        checkpoint = self.get(config)
        if checkpoint:
            return {"values": checkpoint}
        return None