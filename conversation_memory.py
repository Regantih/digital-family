"""
Conversation Memory System for Digital Family
Manages short-term and long-term conversation context
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional


class ConversationMemory:
    """Manages conversation history and user context"""
    
    def __init__(self, user_id: str = "default_user", storage_dir: str = None):
        """
        Initialize conversation memory
        
        Args:
            user_id: Unique identifier for the user
            storage_dir: Directory to store conversation history
        """
        self.user_id = user_id
        self.storage_dir = storage_dir or os.path.join(
            os.path.dirname(__file__), "store"
        )
        os.makedirs(self.storage_dir, exist_ok=True)
        
        self.memory_file = os.path.join(
            self.storage_dir, f"{user_id}_memory.json"
        )
        
        # Load existing memory or create new
        self.memory = self._load_memory()
    
    def _load_memory(self) -> Dict:
        """Load memory from file"""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        
        # Default memory structure
        return {
            "user_id": self.user_id,
            "created_at": datetime.now().isoformat(),
            "conversations": [],
            "mood_history": [],
            "preferences": {},
            "total_conversations": 0
        }
    
    def _save_memory(self):
        """Save memory to file"""
        try:
            with open(self.memory_file, 'w') as f:
                json.dump(self.memory, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save memory: {e}")
    
    def add_conversation(self, family_member: str, user_message: str, 
                        agent_response: str, mood: Optional[str] = None):
        """
        Add a conversation exchange to memory
        
        Args:
            family_member: Name of family member
            user_message: User's message
            agent_response: Agent's response
            mood: Detected mood (optional)
        """
        conversation = {
            "timestamp": datetime.now().isoformat(),
            "family_member": family_member,
            "user_message": user_message,
            "agent_response": agent_response,
            "mood": mood
        }
        
        self.memory["conversations"].append(conversation)
        self.memory["total_conversations"] += 1
        
        # Keep only last 50 conversations to manage file size
        if len(self.memory["conversations"]) > 50:
            self.memory["conversations"] = self.memory["conversations"][-50:]
        
        # Update mood history
        if mood:
            self.memory["mood_history"].append({
                "timestamp": datetime.now().isoformat(),
                "mood": mood
            })
            
            # Keep only last 20 mood entries
            if len(self.memory["mood_history"]) > 20:
                self.memory["mood_history"] = self.memory["mood_history"][-20:]
        
        self._save_memory()
    
    def get_recent_conversations(self, limit: int = 5, 
                                 family_member: Optional[str] = None) -> List[Dict]:
        """
        Get recent conversations
        
        Args:
            limit: Maximum number of conversations to return
            family_member: Filter by specific family member (optional)
        
        Returns:
            List of recent conversations
        """
        conversations = self.memory["conversations"]
        
        if family_member:
            conversations = [
                c for c in conversations 
                if c["family_member"] == family_member
            ]
        
        return conversations[-limit:]
    
    def get_mood_trends(self) -> Dict:
        """
        Analyze mood trends over time
        
        Returns:
            Dictionary with mood statistics
        """
        if not self.memory["mood_history"]:
            return {"message": "No mood history available"}
        
        moods = [entry["mood"] for entry in self.memory["mood_history"]]
        mood_counts = {}
        for mood in moods:
            mood_counts[mood] = mood_counts.get(mood, 0) + 1
        
        most_common = max(mood_counts, key=mood_counts.get)
        
        return {
            "total_entries": len(moods),
            "mood_distribution": mood_counts,
            "most_common_mood": most_common,
            "recent_moods": moods[-5:]
        }
    
    def set_preference(self, key: str, value: any):
        """
        Set a user preference
        
        Args:
            key: Preference key
            value: Preference value
        """
        self.memory["preferences"][key] = value
        self._save_memory()
    
    def get_preference(self, key: str, default: any = None) -> any:
        """
        Get a user preference
        
        Args:
            key: Preference key
            default: Default value if key not found
        
        Returns:
            Preference value or default
        """
        return self.memory["preferences"].get(key, default)
    
    def get_favorite_family_member(self) -> Optional[str]:
        """
        Determine user's most frequently contacted family member
        
        Returns:
            Name of favorite family member or None
        """
        if not self.memory["conversations"]:
            return None
        
        member_counts = {}
        for conv in self.memory["conversations"]:
            member = conv["family_member"]
            member_counts[member] = member_counts.get(member, 0) + 1
        
        return max(member_counts, key=member_counts.get)
    
    def get_summary(self) -> str:
        """
        Get a summary of the user's history with Digital Family
        
        Returns:
            Summary string
        """
        total = self.memory["total_conversations"]
        favorite = self.get_favorite_family_member()
        mood_trends = self.get_mood_trends()
        
        summary = f"You've had {total} conversations with the Digital Family."
        
        if favorite:
            summary += f" You talk to {favorite} most often."
        
        if mood_trends.get("most_common_mood"):
            summary += f" Your most common mood has been {mood_trends['most_common_mood']}."
        
        return summary
    
    def clear_history(self):
        """Clear all conversation history (keeps preferences)"""
        preferences = self.memory["preferences"]
        self.memory = {
            "user_id": self.user_id,
            "created_at": datetime.now().isoformat(),
            "conversations": [],
            "mood_history": [],
            "preferences": preferences,
            "total_conversations": 0
        }
        self._save_memory()
