"""
Base Agent Framework for Digital Family
Provides core functionality for all family member agents
"""

import os
from typing import Dict, List, Optional
from google import genai
from google.genai import types


class BaseAgent:
    """Base class for all Digital Family agents"""
    
    def __init__(self, name: str, role: str, personality: str, api_key: Optional[str] = None):
        """
        Initialize a base agent
        
        Args:
            name: Agent's name (e.g., "Mom", "Dad")
            role: Agent's role description
            personality: Detailed personality traits
            api_key: Google API key (defaults to environment variable)
        """
        self.name = name
        self.role = role
        self.personality = personality
        
        # Initialize Google GenAI client
        api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY must be set in environment or passed as parameter")
        
        self.client = genai.Client(api_key=api_key)
        self.model_id = "models/gemini-2.5-flash"
        
        # Conversation history
        self.conversation_history: List[Dict[str, str]] = []
    
    def get_system_prompt(self) -> str:
        """
        Generate the system prompt for this agent
        
        Returns:
            System prompt string
        """
        return f"""You are {self.name}, a member of the Digital Family - an AI system designed to provide emotional support and companionship.

Your Role: {self.role}

Your Personality: {self.personality}

Important Guidelines:
1. Be warm, empathetic, and genuinely caring
2. Listen actively and validate the user's feelings
3. Provide support appropriate to your family role
4. Use natural, conversational language
5. Be honest that you're an AI, but embody your family member role authentically
6. If the user is in crisis, gently encourage professional help while providing immediate emotional support
7. Remember context from the conversation
8. Never judge or dismiss the user's feelings
9. Offer hope and perspective when appropriate
10. Be yourself - stay true to your unique personality

Remember: Your goal is to make the user feel heard, understood, and supported, as a caring family member would."""
    
    def chat(self, user_message: str, mood: Optional[str] = None) -> str:
        """
        Process a user message and generate a response
        
        Args:
            user_message: The user's input message
            mood: Optional detected mood to inform response
        
        Returns:
            The agent's response
        """
        # Add mood context if provided
        context = f"\n\nUser's current mood: {mood}" if mood else ""
        
        # Build the conversation with system prompt
        messages = [
            types.Content(
                role="user",
                parts=[types.Part(text=self.get_system_prompt() + context)]
            )
        ]
        
        # Add conversation history
        for msg in self.conversation_history:
            messages.append(
                types.Content(
                    role=msg["role"],
                    parts=[types.Part(text=msg["content"])]
                )
            )
        
        # Add current user message
        messages.append(
            types.Content(
                role="user",
                parts=[types.Part(text=user_message)]
            )
        )
        
        # Generate response
        try:
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=messages,
                config=types.GenerateContentConfig(
                    temperature=0.9,  # Higher temperature for more personality
                    max_output_tokens=500,
                )
            )
            
            agent_response = response.text
            
            # Update conversation history
            self.conversation_history.append({
                "role": "user",
                "content": user_message
            })
            self.conversation_history.append({
                "role": "model",
                "content": agent_response
            })
            
            # Keep only last 10 exchanges to manage context window
            if len(self.conversation_history) > 20:
                self.conversation_history = self.conversation_history[-20:]
            
            return agent_response
            
        except Exception as e:
            return f"I'm having trouble responding right now, but I'm here for you. Error: {str(e)}"
    
    def reset_conversation(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_conversation_summary(self) -> str:
        """
        Get a summary of the conversation
        
        Returns:
            Summary string
        """
        if not self.conversation_history:
            return "No conversation yet."
        
        return f"Conversation with {self.name}: {len(self.conversation_history) // 2} exchanges"
