"""
Router Agent for Digital Family
Selects the most appropriate family member(s) based on user needs
"""

from typing import List, Optional
from .mood_detector import MoodDetector


class RouterAgent:
    """Routes users to appropriate family members based on mood and preferences"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize router agent
        
        Args:
            api_key: Google API key for mood detection
        """
        self.mood_detector = MoodDetector(api_key=api_key)
    
    def route(self, user_message: str, preferred_member: Optional[str] = None, 
              use_ai_mood: bool = True) -> dict:
        """
        Route user to appropriate family member(s)
        
        Args:
            user_message: User's input message
            preferred_member: User's preferred family member (if specified)
            use_ai_mood: Whether to use AI mood detection
        
        Returns:
            Dictionary with routing decision and context
        """
        # If user specified a preference, honor it
        if preferred_member:
            return {
                "primary_member": preferred_member,
                "alternatives": [],
                "mood": "user_specified",
                "reason": f"User requested to talk to {preferred_member}"
            }
        
        # Detect mood
        mood_result = self.mood_detector.detect(user_message, use_ai=use_ai_mood)
        mood = mood_result["mood"]
        
        # Get recommended family members
        recommended = self.mood_detector.get_recommended_family(mood)
        
        # Select primary and alternatives
        primary = recommended[0] if recommended else "Mom"
        alternatives = recommended[1:] if len(recommended) > 1 else []
        
        return {
            "primary_member": primary,
            "alternatives": alternatives,
            "mood": mood,
            "mood_confidence": mood_result.get("confidence", "medium"),
            "reason": mood_result.get("reason", "Based on detected mood"),
            "all_recommended": recommended
        }
    
    def get_greeting(self, routing_result: dict) -> str:
        """
        Generate a greeting based on routing decision
        
        Args:
            routing_result: Result from route() method
        
        Returns:
            Greeting message
        """
        primary = routing_result["primary_member"]
        alternatives = routing_result.get("alternatives", [])
        
        greeting = f"I think {primary} would be great to talk to right now."
        
        if alternatives:
            alt_text = " or ".join(alternatives)
            greeting += f" You could also talk to {alt_text} if you prefer."
        
        return greeting
