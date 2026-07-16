"""
Example usage of AutoStream Agent as a library
This shows how to integrate the agent into your own application
"""

from agent.agent import AutoStreamAgent
from agent.main import get_llm
import config


def example_1_basic_chat():
    """Example 1: Basic chat interaction"""
    print("\n" + "="*60)
    print("Example 1: Basic Chat Interaction")
    print("="*60 + "\n")
    
    llm = get_llm()
    agent = AutoStreamAgent(llm=llm)
    
    # Single message
    response = agent.chat("Hi, what's your pricing?")
    print(f"Agent: {response}\n")


def example_2_multi_turn_conversation():
    """Example 2: Multi-turn conversation"""
    print("\n" + "="*60)
    print("Example 2: Multi-turn Conversation")
    print("="*60 + "\n")
    
    llm = get_llm()
    agent = AutoStreamAgent(llm=llm)
    
    messages = [
        "Hi there!",
        "Tell me about your Pro plan",
        "I make YouTube videos and want to sign up"
    ]
    
    for msg in messages:
        print(f"User: {msg}")
        response = agent.chat(msg)
        print(f"Agent: {response}\n")


def example_3_conversation_history():
    """Example 3: Access conversation history"""
    print("\n" + "="*60)
    print("Example 3: Conversation History")
    print("="*60 + "\n")
    
    llm = get_llm()
    agent = AutoStreamAgent(llm=llm)
    
    # Have a conversation
    agent.chat("Hello")
    agent.chat("What's your pricing?")
    agent.chat("I want to try the Pro plan")
    
    # Get history
    history = agent.get_conversation_history()
    print("Full Conversation History:")
    for i, msg in enumerate(history, 1):
        role = msg['role'].upper()
        content = msg['content'][:100] + "..." if len(msg['content']) > 100 else msg['content']
        print(f"{i}. {role}: {content}\n")


def example_4_intermediate_state():
    """Example 4: Access agent state during conversation"""
    print("\n" + "="*60)
    print("Example 4: Agent State Inspection")
    print("="*60 + "\n")
    
    llm = get_llm()
    agent = AutoStreamAgent(llm=llm)
    
    agent.chat("Hi!")
    agent.chat("I love your Pro plan, I want to sign up now!")
    
    # Check state
    print(f"Turn count: {agent.state.turn_count}")
    print(f"Detected intent: {agent.state.user_intent}")
    print(f"Intent confidence: {agent.state.intent_confidence}")
    print(f"Lead collection step: {agent.state.lead_collection_step}")
    print(f"Max turns: {agent.state.max_turns}\n")


def example_5_lead_capture_flow():
    """Example 5: Complete lead capture flow"""
    print("\n" + "="*60)
    print("Example 5: Complete Lead Capture Flow")
    print("="*60 + "\n")
    
    llm = get_llm()
    agent = AutoStreamAgent(llm=llm)
    
    # Simulate lead capture flow
    interactions = [
        ("Hi, I'm interested in your video editing tool", "Initial greeting"),
        ("I create YouTube videos professionally", "Establishing need"),
        ("I'm ready to sign up now!", "Showing high intent"),
    ]
    
    for user_msg, context in interactions:
        print(f"[{context}]")
        print(f"User: {user_msg}")
        response = agent.chat(user_msg)
        print(f"Agent: {response}\n")
        
        # Check if lead capture started
        if agent.state.lead_collection_step > 0:
            print(f"→ Lead collection step: {agent.state.lead_collection_step}\n")


def example_6_rag_context():
    """Example 6: Using RAG to retrieve knowledge"""
    print("\n" + "="*60)
    print("Example 6: RAG Context Retrieval")
    print("="*60 + "\n")
    
    from agent.rag import RAGPipeline
    
    rag = RAGPipeline()
    
    queries = [
        "What is the pricing?",
        "Do you have unlimited videos?",
        "What's your refund policy?",
        "Can I use 4K resolution?"
    ]
    
    for query in queries:
        print(f"Query: {query}")
        results = rag.retrieve(query, k=2)
        print("Retrieved context:")
        for i, result in enumerate(results, 1):
            snippet = result[:150] + "..." if len(result) > 150 else result
            print(f"  {i}. {snippet}")
        print()


def example_7_intent_detection():
    """Example 7: Intent detection"""
    print("\n" + "="*60)
    print("Example 7: Intent Detection")
    print("="*60 + "\n")
    
    from agent.intent_detector import IntentDetector
    
    llm = get_llm()
    detector = IntentDetector(llm)
    
    test_messages = [
        "Hello! How are you?",
        "What are your features?",
        "I'm ready to buy the Pro plan!",
        "Can I get a discount?",
        "I make videos on YouTube"
    ]
    
    print("Intent Detection Results:\n")
    for msg in test_messages:
        intent, confidence = detector.detect_intent(msg)
        print(f"Message: {msg}")
        print(f"  → Intent: {intent.value}")
        print(f"  → Confidence: {confidence:.2f}\n")


def example_8_reset_conversation():
    """Example 8: Reset conversation"""
    print("\n" + "="*60)
    print("Example 8: Reset Conversation")
    print("="*60 + "\n")
    
    llm = get_llm()
    agent = AutoStreamAgent(llm=llm)
    
    # First conversation
    print("First conversation:")
    agent.chat("Hi")
    agent.chat("Tell me about pricing")
    print(f"Messages so far: {len(agent.get_conversation_history())}")
    
    # Reset
    print("\nResetting conversation...")
    agent.reset()
    print(f"Messages after reset: {len(agent.get_conversation_history())}")
    
    # Second conversation
    print("\nSecond conversation:")
    agent.chat("Hello again!")
    print(f"Messages: {len(agent.get_conversation_history())}\n")


if __name__ == "__main__":
    import sys
    
    examples = {
        "1": example_1_basic_chat,
        "2": example_2_multi_turn_conversation,
        "3": example_3_conversation_history,
        "4": example_4_intermediate_state,
        "5": example_5_lead_capture_flow,
        "6": example_6_rag_context,
        "7": example_7_intent_detection,
        "8": example_8_reset_conversation,
    }
    
    if len(sys.argv) > 1 and sys.argv[1] in examples:
        examples[sys.argv[1]]()
    else:
        print("Usage: python examples.py [1-8]")
        print("\nAvailable examples:")
        print("1. Basic Chat Interaction")
        print("2. Multi-turn Conversation")
        print("3. Conversation History")
        print("4. Agent State Inspection")
        print("5. Complete Lead Capture Flow")
        print("6. RAG Context Retrieval")
        print("7. Intent Detection")
        print("8. Reset Conversation")
        print("\nExample: python examples.py 1")
