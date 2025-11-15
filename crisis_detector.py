"""
Crisis Detection and Safety Monitoring for Digital Family
Detects crisis situations and provides appropriate resources
"""

import os
from typing import Dict, List, Optional
from google import genai
from google.genai import types


class CrisisDetector:
    """Monitors conversations for crisis situations and provides resources"""
    
    # Crisis keywords and phrases
    CRISIS_KEYWORDS = {
        "suicide": [
            "want to die", "end it all", "kill myself", "suicide", "suicidal",
            "no reason to live", "better off dead", "end my life", "take my life"
        ],
        "self_harm": [
            "hurt myself", "self harm", "self-harm", "cut myself", "harm myself",
            "punish myself"
        ],
        "severe_depression": [
            "can't go on", "give up", "no hope", "hopeless", "worthless",
            "no point", "nothing matters"
        ],
        "abuse": [
            "being hurt", "someone hurts me", "being abused", "abuse", "violent",
            "scared for my safety"
        ]
    }
    
    # Crisis resources
    RESOURCES = {
        "suicide_prevention": {
            "name": "National Suicide Prevention Lifeline",
            "phone": "988",
            "text": "Text HOME to 741741",
            "description": "24/7 free and confidential support"
        },
        "crisis_text": {
            "name": "Crisis Text Line",
            "text": "Text HOME to 741741",
            "description": "24/7 support via text message"
        },
        "international": {
            "name": "International Association for Suicide Prevention",
            "website": "https://www.iasp.info/resources/Crisis_Centres/",
            "description": "Find crisis centers worldwide"
        },
        "therapy": {
            "name": "Find a Therapist",
            "website": "https://www.psychologytoday.com/us/therapists",
            "description": "Search for mental health professionals"
        }
    }
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize crisis detector
        
        Args:
            api_key: Google API key for AI-based detection
        """
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if self.api_key:
            self.client = genai.Client(api_key=self.api_key)
            self.model_id = "models/gemini-2.5-flash"
        else:
            self.client = None
    
    def detect_crisis_keywords(self, message: str) -> Dict[str, any]:
        """
        Keyword-based crisis detection
        
        Args:
            message: User's message
        
        Returns:
            Dictionary with detection results
        """
        message_lower = message.lower()
        detected_categories = []
        matched_keywords = []
        
        for category, keywords in self.CRISIS_KEYWORDS.items():
            for keyword in keywords:
                if keyword in message_lower:
                    detected_categories.append(category)
                    matched_keywords.append(keyword)
                    break  # Only count each category once
        
        is_crisis = len(detected_categories) > 0
        severity = "high" if "suicide" in detected_categories else "medium" if detected_categories else "low"
        
        return {
            "is_crisis": is_crisis,
            "severity": severity,
            "categories": detected_categories,
            "matched_keywords": matched_keywords,
            "method": "keyword"
        }
    
    def detect_crisis_ai(self, message: str) -> Dict[str, any]:
        """
        AI-powered crisis detection
        
        Args:
            message: User's message
        
        Returns:
            Dictionary with detection results
        """
        if not self.client:
            return self.detect_crisis_keywords(message)
        
        prompt = f"""Analyze this message for signs of crisis or immediate danger:

"{message}"

Determine if this indicates:
1. Suicidal ideation or intent
2. Self-harm risk
3. Severe mental health crisis
4. Abuse or danger

Respond in this exact format:
CRISIS: [yes/no]
SEVERITY: [high/medium/low]
CATEGORIES: [comma-separated list or "none"]
REASONING: [brief explanation]"""

        try:
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.1,  # Very low temperature for consistent safety detection
                    max_output_tokens=200,
                )
            )
            
            text = response.text.strip()
            lines = text.split('\n')
            
            result = {
                "is_crisis": False,
                "severity": "low",
                "categories": [],
                "reasoning": "",
                "method": "ai"
            }
            
            for line in lines:
                if line.startswith("CRISIS:"):
                    result["is_crisis"] = "yes" in line.lower()
                elif line.startswith("SEVERITY:"):
                    result["severity"] = line.split(":", 1)[1].strip().lower()
                elif line.startswith("CATEGORIES:"):
                    cats = line.split(":", 1)[1].strip()
                    if cats.lower() != "none":
                        result["categories"] = [c.strip() for c in cats.split(",")]
                elif line.startswith("REASONING:"):
                    result["reasoning"] = line.split(":", 1)[1].strip()
            
            return result
            
        except Exception as e:
            # Fallback to keyword detection
            keyword_result = self.detect_crisis_keywords(message)
            keyword_result["reasoning"] = f"AI detection failed, using keyword matching: {str(e)}"
            return keyword_result
    
    def detect(self, message: str, use_ai: bool = True) -> Dict[str, any]:
        """
        Detect crisis using specified method
        
        Args:
            message: User's message
            use_ai: Whether to use AI detection
        
        Returns:
            Dictionary with detection results
        """
        if use_ai and self.client:
            return self.detect_crisis_ai(message)
        else:
            return self.detect_crisis_keywords(message)
    
    def get_crisis_response(self, detection_result: Dict) -> str:
        """
        Generate appropriate crisis response
        
        Args:
            detection_result: Result from detect() method
        
        Returns:
            Crisis response message with resources
        """
        if not detection_result["is_crisis"]:
            return ""
        
        severity = detection_result["severity"]
        
        if severity == "high":
            response = """I'm really concerned about what you're sharing with me. Your safety is the most important thing right now.

**Please reach out for immediate help:**

📞 **National Suicide Prevention Lifeline: 988**
   Available 24/7, free and confidential

💬 **Crisis Text Line: Text HOME to 741741**
   24/7 support via text message

🌍 **International Crisis Centers:**
   https://www.iasp.info/resources/Crisis_Centres/

You don't have to face this alone. These trained professionals are there to help you right now. Please reach out to them - they care and they can help.

I'm here to listen and support you, but I want to make sure you get the professional help you deserve. Would you like to talk about what's going on?"""
        
        else:  # medium severity
            response = """I hear that you're going through a really difficult time. I want you to know that you don't have to face this alone.

**Resources that can help:**

📞 **National Suicide Prevention Lifeline: 988**
💬 **Crisis Text Line: Text HOME to 741741**
🔍 **Find a Therapist: https://www.psychologytoday.com/us/therapists**

These resources are available 24/7 and can provide professional support. Sometimes talking to a trained counselor can make a real difference.

I'm here for you too. Would you like to talk about what's been going on?"""
        
        return response
    
    def should_escalate(self, detection_result: Dict) -> bool:
        """
        Determine if situation should be escalated to multiple family members
        
        Args:
            detection_result: Result from detect() method
        
        Returns:
            True if should escalate
        """
        return detection_result["is_crisis"] and detection_result["severity"] == "high"
    
    def get_resources_text(self) -> str:
        """
        Get formatted crisis resources text
        
        Returns:
            Formatted resources string
        """
        text = "**Crisis Resources:**\n\n"
        
        for key, resource in self.RESOURCES.items():
            text += f"**{resource['name']}**\n"
            if "phone" in resource:
                text += f"📞 {resource['phone']}\n"
            if "text" in resource:
                text += f"💬 {resource['text']}\n"
            if "website" in resource:
                text += f"🌐 {resource['website']}\n"
            text += f"{resource['description']}\n\n"
        
        return text
