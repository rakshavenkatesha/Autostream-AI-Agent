import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

def get_llm():
    """
    Initialize and return the LLM based on configuration
    """
    import config
    
    llm_provider = config.LLM_PROVIDER.lower()
    llm_model = config.LLM_MODEL
    temperature = config.LLM_TEMPERATURE
    
    if llm_provider == "openai":
        from langchain_openai import ChatOpenAI
        api_key = config.OPENAI_API_KEY
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        return ChatOpenAI(model=llm_model, temperature=temperature, api_key=api_key)
    
    elif llm_provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI
        api_key = config.GEMINI_API_KEY
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        return ChatGoogleGenerativeAI(model=llm_model, api_key=api_key, temperature=temperature)
    
    elif llm_provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        api_key = config.ANTHROPIC_API_KEY
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment variables")
        return ChatAnthropic(model=llm_model, api_key=api_key, temperature=temperature)
    
    else:
        raise ValueError(f"Unsupported LLM provider: {llm_provider}")


def main():
    """Main entry point for the agent"""
    from agent.agent import AutoStreamAgent
    
    print("\n" + "="*60)
    print("🤖 AutoStream AI Agent - Interactive Chat")
    print("="*60)
    print("\nInitializing agent...\n")
    
    try:
        # Get LLM
        llm = get_llm()
        print(f"✓ LLM initialized: {os.getenv('LLM_PROVIDER', 'openai')} ({os.getenv('LLM_MODEL', 'gpt-4o-mini')})")
        
        # Initialize agent
        agent = AutoStreamAgent(llm=llm, max_turns=6)
        print("✓ Agent initialized with RAG pipeline")
        print("✓ Intent detection ready")
        print("✓ Lead capture enabled")
        
        print("\n" + "="*60)
        print("Start chatting! Type 'quit' to exit, 'history' to see conversation, 'reset' to start over")
        print("="*60 + "\n")
        
        # Interactive chat loop
        while True:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == "quit":
                print("\nAgent: Goodbye! Thank you for using AutoStream AI Agent. 👋\n")
                break
            
            if user_input.lower() == "history":
                print("\n--- Conversation History ---")
                for i, msg in enumerate(agent.get_conversation_history(), 1):
                    print(f"{i}. {msg['role'].upper()}: {msg['content']}\n")
                print("-" * 40 + "\n")
                continue
            
            if user_input.lower() == "reset":
                agent.reset()
                print("\nAgent: Conversation reset. Let's start fresh!\n")
                continue
            
            # Process message
            response = agent.chat(user_input)
            print(f"\nAgent: {response}\n")
            
            # Check turn limit
            if agent.state.turn_count >= agent.state.max_turns:
                print("Agent: We've reached the end of our conversation. Thank you for chatting! 👋\n")
                break
    
    except KeyError as e:
        print(f"\n❌ Error: Missing environment variable: {e}")
        print("Please set up your .env file with the required API keys.")
        print("See .env.example for the format.")
    except Exception as e:
        print(f"\n❌ Error initializing agent: {e}")
        print("Please check your configuration and try again.")
        raise


def demo_conversation():
    """
    Run a demo conversation to showcase agent capabilities
    """
    from agent.agent import AutoStreamAgent
    
    print("\n" + "="*70)
    print("🎬 AutoStream AI Agent - Demo Conversation")
    print("="*70 + "\n")
    
    # Demo messages
    demo_messages = [
        "Hi, I'd like to know more about your pricing",
        "Can you tell me about the Pro plan?",
        "Sounds interesting! I create content for YouTube and I'm ready to try it",
        "My name is Sarah Johnson",
        "sarah.johnson@email.com",
        "YouTube"
    ]
    
    try:
        llm = get_llm()
        agent = AutoStreamAgent(llm=llm)
        
        print("Starting demo conversation...\n")
        
        for i, user_msg in enumerate(demo_messages, 1):
            print(f"User (Turn {i}): {user_msg}")
            response = agent.chat(user_msg)
            print(f"Agent: {response}\n")
            print("-" * 70 + "\n")
    
    except Exception as e:
        print(f"Error running demo: {e}")
        raise


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        demo_conversation()
    else:
        main()
