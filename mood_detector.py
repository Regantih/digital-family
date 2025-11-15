"""
Mood Detection System for Digital Family
Analyzes user input to detect emotional state
"""

import os
from typing import Dict, Optional
from google import genai
from google.genai import types


class MoodDetector:
    """Detects user's emotional state from their message"""
    
    # Mood categories and their characteristics
    MOODS = {
        "sad": {
            "description": "Feeling down, depressed, or hopeless",
            "keywords": ["sad", "depressed", "down", "hopeless", "crying", "tears", "miserable"],
            "recommended_family": ["Mom", "Grandmother"]
        },
        "anxious": {
            "description": "Feeling worried, stressed, or fearful about the future",
            "keywords": ["anxious", "worried", "stressed", "scared", "nervous", "panic", "fear"],
            "recommended_family": ["Dad", "Grandfather"]
        },
        "angry": {
            "description": "Feeling frustrated, mad, or upset about something",
            "keywords": ["angry", "mad", "frustrated", "upset", "furious", "annoyed"],
            "recommended_family": ["Uncle", "Brother"]
        },
        "lonely": {
            "description": "Feeling isolated, alone, or disconnected",
            "keywords": ["lonely", "alone", "isolated", "nobody", "no one", "empty"],
            "recommended_family": ["Sister", "Aunt"]
        },
        "confused": {
            "description": "Feeling lost, uncertain, or needing direction",
            "keywords": ["confused", "lost", "don't know", "uncertain", "stuck", "direction"],
            "recommended_family": ["Grandfather", "Dad"]
        },
        "hopeful": {
            "description": "Feeling positive or optimistic",
            "keywords": ["hopeful", "better", "good", "happy", "excited", "optimistic"],
            "recommended_family": ["Aunt", "Uncle"]
        },
        "neutral": {
            "description": "Casual conversation or seeking general advice",
            "keywords": [],
            "recommended_family": ["Mom", "Dad"]
        }
    }
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize mood detector
        
        Args:
            api_key: Google API key (defaults to environment variable)
        """
        api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY must be set")
        
        self.client = genai.Client(api_key=api_key)
        self.model_id = "models/gemini-2.5-flash"
    
    def detect_mood_simple(self, message: str) -> str:
        """
        Simple keyword-based mood detection
        
        Args:
            message: User's message
        
        Returns:
            Detected mood category
        """
        message_lower = message.lower()
        
        # Check for keywords in each mood
        mood_scores = {}
        for mood, info in self.MOODS.items():
            if mood == "neutral":
                continue
            score = sum(1 for keyword in info["keywords"] if keyword in message_lower)
            if score > 0:
                mood_scores[mood] = score
        
        # Return mood with highest score, or neutral if none found
        if mood_scores:
            return max(mood_scores, key=mood_scores.get)
        return "neutral"
    
    def detect_mood_ai(self, message: str) -> Dict[str, any]:
        """
        AI-powered mood detection using LLM
        
        Args:
            message: User's message
        
        Returns:
            Dictionary with mood, confidence, and reasoning
        """
        prompt = f"""Analyze the emotional state of the person who wrote this message:

"{message}"

Classify their mood into ONE of these categories:
- sad: Feeling down, depressed, or hopeless
- anxious: Feeling worried, stressed, or fearful
- angry: Feeling frustrated, mad, or upset
- lonely: Feeling isolated or disconnected
- confused: Feeling lost or uncertain
- hopeful: Feeling positive or optimistic
- neutral: Casual conversation or general advice-seeking

Respond in this exact format:
MOOD: [category]
CONFIDENCE: [high/medium/low]
REASON: [brief explanation]"""

        try:
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.3,  # Lower temperature for more consistent classification
                    max_output_tokens=150,
                )
            )
            
            # Parse response
            text = response.text.strip()
            lines = text.split('\n')
            
            result = {
                "mood": "neutral",
                "confidence": "medium",
                "reason": "Unable to determine"
            }
            
            for line in lines:
                if line.startswith("MOOD:"):
                    result["mood"] = line.split(":", 1)[1].strip().lower()
                elif line.startswith("CONFIDENCE:"):
                    result["confidence"] = line.split(":", 1)[1].strip().lower()
                elif line.startswith("REASON:"):
                    result["reason"] = line.split(":", 1)[1].strip()
            
            return result
            
        except Exception as e:
            # Fallback to simple detection
            return {
                "mood": self.detect_mood_simple(message),
                "confidence": "low",
                "reason": f"AI detection failed, using keyword matching: {str(e)}"
            }
    
    def detect(self, message: str, use_ai: bool = True) -> Dict[str, any]:
        """
        Detect mood using specified method
        
        Args:
            message: User's message
            use_ai: Whether to use AI detection (True) or simple keyword matching (False)
        
        Returns:
            Dictionary with mood detection results
        """
        if use_ai:
            return self.detect_mood_ai(message)
        else:
            return {
                "mood": self.detect_mood_simple(message),
                "confidence": "medium",
                "reason": "Keyword-based detection"
            }
    
    def get_recommended_family(self, mood: str) -> list:
        """
        Get recommended family members for a given mood
        
        Args:
            mood: Detected mood category
        
        Returns:
            List of recommended family member names
        """
        if mood in self.MOODS:
            return self.MOODS[mood]["recommended_family"]
        return ["Mom", "Dad"]  # Default fallback
