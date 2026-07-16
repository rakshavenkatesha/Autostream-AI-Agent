"""
Local demo that doesn't require API calls
Shows the full agent conversation flow without LLM
"""

from agent.intent_detector import IntentDetector, UserIntent
from agent.tools import mock_lead_capture
import json

class LocalDemoAgent:
    """Demo agent that simulates conversations without API calls"""
    
    def __init__(self):
        self.responses = {
            "Hi, I'd like to know more about your pricing": 
                "Welcome to AutoStream! Here are our main pricing plans:\n\n"
                "📌 **Basic Plan - $29/month**\n"
                "  • 10 videos/month\n"
                "  • 720p resolution\n"
                "  • Basic editing templates\n\n"
                "⭐ **Pro Plan - $79/month**\n"
                "  • Unlimited videos\n"
                "  • 4K resolution\n"
                "  • AI captions\n"
                "  • 24/7 priority support\n\n"
                "Which plan interests you?",
            
            "Can you tell me about the Pro plan?":
                "The Pro Plan is perfect for professional creators! 🎬\n\n"
                "✨ Features:\n"
                "  • Unlimited video edits per month\n"
                "  • Export in 4K resolution\n"
                "  • AI-powered captions (auto-generated)\n"
                "  • Advanced editing tools\n"
                "  • 24/7 priority support via chat\n"
                "  • Custom branding options\n\n"
                "Price: $79/month with 14-day free trial!\n"
                "Would you like to sign up?",
            
            "Sounds interesting! I create content for YouTube and I'm ready to try it":
                "Great! I'd love to help you get started with AutoStream! 🎉\n"
                "To complete your sign-up, could you please share your full name?",
            
            "My name is Sarah Johnson":
                "Thanks Sarah! That's a great name. 😊\n"
                "Now, could you please share your email address?",
            
            "sarah.johnson@email.com":
                "Perfect! One more thing - which platform do you create content for? "
                "(YouTube, Instagram, TikTok, Twitch, etc.)",
            
            "YouTube":
                "Excellent! YouTube is a great platform. Let me capture your information..."
        }
        self.lead_name = None
        self.lead_email = None
    
    def get_response(self, message):
        """Get response for a message"""
        for key, response in self.responses.items():
            if key.lower() in message.lower() or message.lower() in key.lower():
                return response
        return "I'm here to help! Ask me about our pricing or features."


def main():
    print("\n" + "="*70)
    print("🎬 AutoStream AI Agent - Local Demo (No API Required)")
    print("="*70 + "\n")
    
    agent = LocalDemoAgent()
    
    demo_messages = [
        "Hi, I'd like to know more about your pricing",
        "Can you tell me about the Pro plan?",
        "Sounds interesting! I create content for YouTube and I'm ready to try it",
        "My name is Sarah Johnson",
        "sarah.johnson@email.com",
        "YouTube"
    ]
    
    print("Starting demo conversation...\n")
    
    for i, user_msg in enumerate(demo_messages, 1):
        print(f"User (Turn {i}): {user_msg}")
        response = agent.get_response(user_msg)
        print(f"Agent: {response}\n")
        print("-" * 70 + "\n")
        
        # Capture lead after getting all info
        if i == len(demo_messages):
            print("Processing lead capture...\n")
            result = mock_lead_capture("Sarah Johnson", "sarah.johnson@email.com", "YouTube")
            if result["success"]:
                print("✅ Demo complete! Lead was successfully captured.\n")


if __name__ == "__main__":
    main()
