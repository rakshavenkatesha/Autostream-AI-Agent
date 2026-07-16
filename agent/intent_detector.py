from enum import Enum
from typing import Tuple, Any
from langchain_core.messages import HumanMessage


class UserIntent(Enum):
    """User intent categories"""
    CASUAL_GREETING = "casual_greeting"
    PRODUCT_INQUIRY = "product_inquiry"
    HIGH_INTENT_LEAD = "high_intent_lead"
    UNKNOWN = "unknown"


class IntentDetector:
    """
    Detects user intent from chat messages
    """
    
    def __init__(self, llm: Any):
        self.llm = llm
    
    def detect_intent(self, message: str) -> Tuple[UserIntent, float]:
        """
        Detect user intent from message
        
        Args:
            message: User message
            
        Returns:
            Tuple of (intent, confidence_score)
        """
        # High-intent keywords
        high_intent_keywords = [
            "sign up", "signup", "ready", "i want", "let's go", "purchase", 
            "buy", "subscribe", "interested", "show me how", "pricing",
            "my youtube", "my instagram", "my tiktok", "my twitch",
            "for my channel", "for my creator", "i'm ready"
        ]
        
        # Greeting keywords
        greeting_keywords = [
            "hello", "hi", "hey", "greetings", "what's up", "how are you",
            "good morning", "good afternoon", "good evening"
        ]
        
        message_lower = message.lower()
        
        # Check for high-intent signals
        high_intent_score = sum(1 for keyword in high_intent_keywords if keyword in message_lower)
        
        # Check for greeting signals
        greeting_score = sum(1 for keyword in greeting_keywords if keyword in message_lower)
        
        # Determine intent based on scores
        if high_intent_score > 0:
            confidence = min(0.95, high_intent_score * 0.3)
            return UserIntent.HIGH_INTENT_LEAD, confidence
        elif greeting_score > 0 and high_intent_score == 0:
            confidence = min(0.95, greeting_score * 0.5)
            return UserIntent.CASUAL_GREETING, confidence
        elif any(keyword in message_lower for keyword in ["price", "cost", "plan", "feature", "what", "how"]):
            confidence = 0.7
            return UserIntent.PRODUCT_INQUIRY, confidence
        else:
            return UserIntent.UNKNOWN, 0.5
    
    def detect_intent_with_llm(self, message: str, conversation_history: list | None = None) -> Tuple[UserIntent, float]:
        """
        Detect intent using LLM for more sophisticated analysis
        
        Args:
            message: User message
            conversation_history: List of previous messages
            
        Returns:
            Tuple of (intent, confidence_score)
        """
        try:
            history_context = ""
            if conversation_history:
                history_context = "\n".join([
                    f"{msg['role']}: {msg['content']}" 
                    for msg in conversation_history[-3:]  # Last 3 messages for context
                ])
            
            prompt = f"""You are an intent detection expert. Analyze the user's message to determine their intent.

Conversation History:
{history_context}

New User Message: {message}

Classify the intent as ONE of:
1. CASUAL_GREETING - Simple greeting or small talk
2. PRODUCT_INQUIRY - Asking about features, pricing, or general information
3. HIGH_INTENT_LEAD - Shows strong intent to purchase, sign up, or try the product
4. UNKNOWN - Cannot determine

Also provide a confidence score (0-1).

Respond in this exact format:
INTENT: [INTENT_NAME]
CONFIDENCE: [0-1]
REASONING: [Brief explanation]
"""
            
            response = self.llm.invoke([HumanMessage(content=prompt)])
            response_text = response.content.lower()
            
            # Parse response
            if "high_intent_lead" in response_text:
                intent = UserIntent.HIGH_INTENT_LEAD
            elif "casual_greeting" in response_text:
                intent = UserIntent.CASUAL_GREETING
            elif "product_inquiry" in response_text:
                intent = UserIntent.PRODUCT_INQUIRY
            else:
                intent = UserIntent.UNKNOWN
            
            # Extract confidence
            try:
                confidence_start = response_text.find("confidence:") + len("confidence:")
                confidence_str = response_text[confidence_start:confidence_start+5].strip()
                confidence = float(confidence_str.split()[0])
            except:
                confidence = 0.5
            
            return intent, confidence
        except Exception as e:
            print(f"Error in LLM intent detection: {e}. Falling back to simple detection.")
            return self.detect_intent(message)
    
    @staticmethod
    def requires_lead_capture(intent: UserIntent) -> bool:
        """Check if intent requires lead capture"""
        return intent == UserIntent.HIGH_INTENT_LEAD
