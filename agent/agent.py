from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from enum import Enum
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph

from agent.rag import RAGPipeline
from agent.intent_detector import IntentDetector, UserIntent
from agent.tools import mock_lead_capture, LeadValidator


class AgentState(Enum):
    """Agent states in the conversation flow"""
    GREETING = "greeting"
    ANSWERING = "answering"
    LEAD_DETECTION = "lead_detection"
    LEAD_COLLECTION = "lead_collection"
    LEAD_CAPTURE = "lead_capture"
    COMPLETE = "complete"


@dataclass
class ConversationState:
    """State object for managing conversation flow"""
    messages: List[Dict[str, str]] = field(default_factory=list)
    current_state: AgentState = AgentState.GREETING
    user_intent: Optional[UserIntent] = None
    intent_confidence: float = 0.0
    
    # Lead information collection
    lead_name: Optional[str] = None
    lead_email: Optional[str] = None
    lead_platform: Optional[str] = None
    lead_collection_step: int = 0  # 0: None, 1: Asked name, 2: Asked email, 3: Asked platform
    
    # Tracking
    turn_count: int = 0
    max_turns: int = 6


class AutoStreamAgent:
    """
    Conversational AI Agent for AutoStream using LangGraph
    """
    
    def __init__(self, llm: Any, max_turns: int = 6):
        self.llm = llm
        self.intent_detector = IntentDetector(llm)
        self.rag_pipeline = RAGPipeline()
        self.state = ConversationState(max_turns=max_turns)
        self.graph = self._build_graph()
        
        # System prompt with knowledge base context
        self.system_prompt = self._build_system_prompt()
    
    def _build_system_prompt(self) -> str:
        """Build system prompt with knowledge base context"""
        kb_context = self.rag_pipeline.get_full_context()
        
        return f"""You are AutoStream AI Agent, a helpful sales assistant for AutoStream - 
an AI-powered automated video editing platform for content creators.

Your role is to:
1. Answer questions about AutoStream's features and pricing accurately
2. Identify users interested in purchasing or trying the product
3. Collect lead information when appropriate
4. Be conversational and helpful

IMPORTANT RULES:
- Always provide accurate information from the knowledge base
- Only collect lead information when the user shows high intent
- Be concise and natural in your responses
- If unsure, ask clarifying questions

AutoStream Knowledge Base:
{kb_context}

Remember: You must retrieve information from the knowledge base to answer questions accurately.
"""
    
    def _build_graph(self) -> Any:
        """Build LangGraph state machine for the agent"""
        # Define the graph
        graph = StateGraph(dict)
        
        # Add nodes for each state
        graph.add_node("greeting", self._handle_greeting)
        graph.add_node("answer_query", self._handle_query)
        graph.add_node("detect_lead", self._detect_lead_intent)
        graph.add_node("collect_lead", self._collect_lead_info)
        graph.add_node("capture_lead", self._execute_lead_capture)
        graph.add_node("end", self._handle_end)
        
        # Define edges/transitions
        graph.add_edge("greeting", "answer_query")
        graph.add_edge("answer_query", "detect_lead")
        
        # Conditional edge from detect_lead
        graph.add_conditional_edges(
            "detect_lead",
            self._should_collect_lead,
            {
                "collect_lead": "collect_lead",
                "answer_query": "answer_query",
                "end": "end"
            }
        )
        
        # Conditional edge from collect_lead
        graph.add_conditional_edges(
            "collect_lead",
            self._is_lead_complete,
            {
                "capture_lead": "capture_lead",
                "collect_lead": "collect_lead",
                "end": "end"
            }
        )
        
        graph.add_edge("capture_lead", "end")
        
        # Set entry point
        graph.set_entry_point("greeting")
        
        return graph.compile()
    
    def _handle_greeting(self, state: dict) -> dict:
        """Handle initial greeting"""
        state["response"] = "👋 Hi! Welcome to AutoStream. I'm here to help you learn about our video editing tools. What can I help you with today?"
        state["internal_state"] = "greeting_complete"
        return state
    
    def _handle_query(self, state: dict) -> dict:
        """Handle user query with RAG"""
        if "user_message" not in state:
            return state
        
        user_message = state["user_message"]
        
        # Retrieve relevant context from knowledge base
        retrieved_context = self.rag_pipeline.retrieve(user_message, k=3)
        context_str = "\n".join(retrieved_context) if retrieved_context else "No specific information found in knowledge base"
        
        # Build prompt with retrieved context
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=f"""Knowledge base context:
{context_str}

User question: {user_message}

Provide a helpful, accurate response based on the knowledge base context.""")
        ]
        
        # Get response from LLM
        response = self.llm.invoke(messages)
        
        state["response"] = response.content
        state["retrieved_context"] = retrieved_context
        return state
    
    def _detect_lead_intent(self, state: dict) -> dict:
        """Detect if user shows high-intent"""
        if "user_message" not in state:
            return state
        
        user_message = state["user_message"]
        
        # Use LLM-based intent detection
        intent, confidence = self.intent_detector.detect_intent_with_llm(
            user_message,
            conversation_history=self.state.messages[-4:]
        )
        
        state["user_intent"] = intent
        state["intent_confidence"] = confidence
        
        return state
    
    def _should_collect_lead(self, state: dict) -> str:
        """Determine if we should start lead collection"""
        intent = state.get("user_intent")
        confidence = state.get("intent_confidence", 0)
        turn_count = state.get("turn_count", 0)
        
        if intent == UserIntent.HIGH_INTENT_LEAD and confidence > 0.7:
            return "collect_lead"
        elif turn_count >= self.state.max_turns:
            return "end"
        else:
            return "answer_query"
    
    def _collect_lead_info(self, state: dict) -> dict:
        """Collect lead information step by step"""
        lead_step = state.get("lead_collection_step", 0)
        response = ""
        
        if lead_step == 0:
            response = "Great! I'd love to help you get started. Could you please share your full name?"
            state["lead_collection_step"] = 1
        elif lead_step == 1:
            state["lead_name"] = state.get("user_message", "").strip()
            response = f"Thanks {state['lead_name']}! Could you please share your email address?"
            state["lead_collection_step"] = 2
        elif lead_step == 2:
            state["lead_email"] = state.get("user_message", "").strip()
            response = "Perfect! Which platform are you creating content for? (YouTube, Instagram, TikTok, Twitch, etc.)"
            state["lead_collection_step"] = 3
        elif lead_step == 3:
            state["lead_platform"] = state.get("user_message", "").strip()
            state["lead_collection_step"] = 4  # Ready for capture
        
        state["response"] = response
        return state
    
    def _is_lead_complete(self, state: dict) -> str:
        """Check if all lead information is collected"""
        if all([
            state.get("lead_name"),
            state.get("lead_email"),
            state.get("lead_platform")
        ]):
            return "capture_lead"
        elif state.get("lead_collection_step", 0) < 3:
            return "collect_lead"
        else:
            return "end"
    
    def _execute_lead_capture(self, state: dict) -> dict:
        """Execute lead capture with validation"""
        name = state.get("lead_name", "").strip()
        email = state.get("lead_email", "").strip()
        platform = state.get("lead_platform", "").strip()
        
        # Validate lead information
        is_valid, error_msg = LeadValidator.validate_all(name, email, platform)
        
        if is_valid:
            # Call mock API
            result = mock_lead_capture(name, email, platform)
            
            if result["success"]:
                state["response"] = f"""Excellent! 🎉 Your lead has been captured successfully!

Lead ID: {result['data']['lead_id']}

We'll reach out to you shortly at {email} to get you set up with AutoStream. 
Thank you for your interest! You're going to love what AutoStream can do for your content creation."""
            else:
                state["response"] = f"There was an issue capturing your lead: {result['error']}"
        else:
            state["response"] = f"There was an issue with your information: {error_msg} Please try again."
        
        state["lead_captured"] = is_valid
        return state
    
    def _handle_end(self, state: dict) -> dict:
        """Handle conversation end"""
        if not state.get("response"):
            state["response"] = "Thank you for chatting with me! Feel free to reach out anytime you have questions about AutoStream. 👋"
        return state
    
    def chat(self, user_message: str) -> str:
        """
        Process user message and return agent response
        
        Args:
            user_message: User's message
            
        Returns:
            Agent's response
        """
        self.state.turn_count += 1
        self.state.messages.append({"role": "user", "content": user_message})
        
        # Prepare state for graph
        graph_state = {
            "user_message": user_message,
            "turn_count": self.state.turn_count,
            "lead_collection_step": self.state.lead_collection_step,
            "lead_name": self.state.lead_name,
            "lead_email": self.state.lead_email,
            "lead_platform": self.state.lead_platform,
        }
        
        # Run graph
        result = self.graph.invoke(graph_state)
        
        # Update state
        self.state.lead_collection_step = result.get("lead_collection_step", self.state.lead_collection_step)
        self.state.lead_name = result.get("lead_name", self.state.lead_name)
        self.state.lead_email = result.get("lead_email", self.state.lead_email)
        self.state.lead_platform = result.get("lead_platform", self.state.lead_platform)
        self.state.user_intent = result.get("user_intent", self.state.user_intent)
        self.state.intent_confidence = result.get("intent_confidence", self.state.intent_confidence)
        
        response = result.get("response", "I apologize, but I couldn't process that. Please try again.")
        
        # Store response in history
        self.state.messages.append({"role": "assistant", "content": response})
        
        return response
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get full conversation history"""
        return self.state.messages
    
    def reset(self):
        """Reset agent state for new conversation"""
        self.state = ConversationState(max_turns=self.state.max_turns)
