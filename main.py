"""
Digital Family - Main Application
An emotionally intelligent multi-agent AI system for companionship and support
"""

import os
from typing import Optional
from agents import create_family_member, list_family_members
from utils.mood_detector import MoodDetector
from utils.router import RouterAgent
from memory.conversation_memory import ConversationMemory
from safety.crisis_detector import CrisisDetector


class DigitalFamily:
    """Main Digital Family application orchestrator"""
    
    def __init__(self, user_id: str = "default_user", api_key: Optional[str] = None):
        """
        Initialize Digital Family system
        
        Args:
            user_id: Unique identifier for the user
            api_key: Google API key (defaults to environment variable)
        """
        self.user_id = user_id
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY must be set in environment or passed as parameter")
        
        # Initialize components
        self.router = RouterAgent(api_key=self.api_key)
        self.memory = ConversationMemory(user_id=user_id)
        self.crisis_detector = CrisisDetector(api_key=self.api_key)
        
        # Current active family member
        self.current_member = None
        self.current_agent = None
    
    def start_conversation(self, preferred_member: Optional[str] = None, 
                          initial_message: Optional[str] = None) -> str:
        """
        Start a conversation with a family member
        
        Args:
            preferred_member: Preferred family member name (optional)
            initial_message: User's initial message for routing (optional)
        
        Returns:
            Greeting message
        """
        # If no preference and no message, show options
        if not preferred_member and not initial_message:
            members = list_family_members()
            greeting = "Welcome to Digital Family! 💙\n\n"
            greeting += "Who would you like to talk to today?\n\n"
            for member in members:
                greeting += f"  • {member}\n"
            greeting += "\nOr just tell me how you're feeling, and I'll suggest someone!"
            return greeting
        
        # Route to appropriate family member
        routing = self.router.route(
            initial_message or "I want to talk",
            preferred_member=preferred_member
        )
        
        member_name = routing["primary_member"]
        self.current_member = member_name
        self.current_agent = create_family_member(member_name, api_key=self.api_key)
        
        # Generate greeting
        greeting = f"Connecting you with {member_name}...\n\n"
        
        if routing["mood"] != "user_specified":
            greeting += f"(I noticed you might be feeling {routing['mood']}. "
            greeting += f"{member_name} is great for this!)\n\n"
        
        # Get initial response from family member
        if initial_message:
            response = self.chat(initial_message)
            return greeting + response
        else:
            return greeting + f"{member_name} is here for you. What's on your mind?"
    
    def chat(self, user_message: str) -> str:
        """
        Send a message to the current family member
        
        Args:
            user_message: User's message
        
        Returns:
            Family member's response
        """
        if not self.current_agent:
            return "Please start a conversation first by choosing a family member!"
        
        # Check for crisis
        crisis_result = self.crisis_detector.detect(user_message, use_ai=True)
        
        # If crisis detected, provide resources first
        crisis_response = ""
        if crisis_result["is_crisis"]:
            crisis_response = self.crisis_detector.get_crisis_response(crisis_result)
            crisis_response += "\n\n---\n\n"
        
        # Get mood for context
        mood_result = self.router.mood_detector.detect(user_message, use_ai=True)
        mood = mood_result["mood"]
        
        # Get response from family member
        agent_response = self.current_agent.chat(user_message, mood=mood)
        
        # Handle None response
        if agent_response is None:
            agent_response = "I'm here for you, but I'm having trouble responding right now."
        
        # Save to memory
        self.memory.add_conversation(
            family_member=self.current_member,
            user_message=user_message,
            agent_response=agent_response,
            mood=mood
        )
        
        # Combine crisis response (if any) with agent response
        return crisis_response + agent_response
    
    def switch_family_member(self, member_name: str) -> str:
        """
        Switch to a different family member
        
        Args:
            member_name: Name of family member to switch to
        
        Returns:
            Confirmation message
        """
        try:
            self.current_member = member_name
            self.current_agent = create_family_member(member_name, api_key=self.api_key)
            return f"Switched to {member_name}. They're here for you now!"
        except ValueError as e:
            return str(e)
    
    def get_memory_summary(self) -> str:
        """Get summary of conversation history"""
        return self.memory.get_summary()
    
    def list_members(self) -> list:
        """Get list of all family members"""
        return list_family_members()
    
    def end_conversation(self) -> str:
        """End the current conversation"""
        if self.current_member:
            farewell = f"{self.current_member} is always here when you need them. Take care! 💙"
            self.current_agent = None
            self.current_member = None
            return farewell
        return "Take care! The Digital Family is always here for you. 💙"


def main():
    """Main CLI interface for Digital Family"""
    print("=" * 60)
    print("           🏠 Welcome to Digital Family 🏠")
    print("=" * 60)
    print("\nAn AI companion system for emotional support and guidance")
    print("Talk to different family members based on your needs\n")
    
    # Check for API key
    if not os.getenv("GOOGLE_API_KEY"):
        print("❌ Error: GOOGLE_API_KEY environment variable not set")
        print("\nPlease set your Google API key:")
        print("  export GOOGLE_API_KEY='your-api-key-here'")
        return
    
    # Initialize Digital Family
    try:
        family = DigitalFamily()
    except Exception as e:
        print(f"❌ Error initializing Digital Family: {e}")
        return
    
    # Show welcome and options
    print(family.start_conversation())
    print("\n" + "=" * 60)
    print("Commands: 'switch [name]', 'members', 'summary', 'quit'")
    print("=" * 60 + "\n")
    
    # Main conversation loop
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.lower() == "quit" or user_input.lower() == "exit":
                print("\n" + family.end_conversation())
                break
            
            elif user_input.lower() == "members":
                members = family.list_members()
                print("\nAvailable family members:")
                for member in members:
                    print(f"  • {member}")
                print()
                continue
            
            elif user_input.lower() == "summary":
                print("\n" + family.get_memory_summary() + "\n")
                continue
            
            elif user_input.lower().startswith("switch "):
                member_name = user_input[7:].strip()
                print("\n" + family.switch_family_member(member_name) + "\n")
                continue
            
            # First message - start conversation
            if not family.current_agent:
                # Check if user specified a family member
                members = family.list_members()
                specified_member = None
                for member in members:
                    if member.lower() in user_input.lower():
                        specified_member = member
                        break
                
                response = family.start_conversation(
                    preferred_member=specified_member,
                    initial_message=user_input
                )
            else:
                # Continue conversation
                response = family.chat(user_input)
            
            print(f"\n{family.current_member}: {response}\n")
            
        except KeyboardInterrupt:
            print("\n\n" + family.end_conversation())
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")


if __name__ == "__main__":
    main()
