# Supabase Checkpointer for LangGraph
import os
import json
from typing import Any, Dict, List, Optional, Tuple
from datetime import datetime
from supabase import create_client, Client
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langchain_core.messages.utils import message_to_dict, messages_from_dict

class SupabaseCheckpointer:
    """LangGraph checkpointer using Supabase as the backend storage."""
    
    def __init__(self, supabase_url: str, supabase_key: str):
        self.client: Client = create_client(supabase_url, supabase_key)
        self.table_name = "chat_checkpoints"
        self._ensure_table_exists()
    
    def _ensure_table_exists(self):
        """Ensure the checkpoints table exists in Supabase."""
        # Note: In production, you should create this table manually in Supabase
        # This is just for reference of the schema needed
        pass
    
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
            
        except Exception as e:
            print(f"Error storing checkpoint: {e}")
    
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
            
            return {
                "messages": messages,
                "metadata": json.loads(data.get("metadata", "{}"))
            }
            
        except Exception as e:
            print(f"Error retrieving checkpoint: {e}")
            return None
    
    def list(self, config: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """List all checkpoints (thread IDs) from Supabase."""
        try:
            result = self.client.table(self.table_name).select("thread_id").execute()
            
            checkpoints = []
            for row in result.data:
                checkpoints.append({
                    "config": {
                        "configurable": {
                            "thread_id": row["thread_id"]
                        }
                    }
                })
            
            return checkpoints
            
        except Exception as e:
            print(f"Error listing checkpoints: {e}")
            return []
    
    def get_state(self, config: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Get the current state for a thread."""
        checkpoint = self.get(config)
        if checkpoint:
            return {"values": checkpoint}
        return None