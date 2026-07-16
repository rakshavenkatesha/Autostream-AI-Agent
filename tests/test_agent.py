"""Unit tests for AutoStream Agent"""

import pytest
import json
from agent.agent import AutoStreamAgent, AgentState, ConversationState
from agent.intent_detector import IntentDetector, UserIntent
from agent.rag import RAGPipeline
from agent.tools import mock_lead_capture, LeadValidator


class TestRAGPipeline:
    """Tests for RAG pipeline"""
    
    def test_knowledge_base_loading(self):
        """Test that knowledge base loads correctly"""
        rag = RAGPipeline()
        assert rag.knowledge_base is not None
        assert "pricing_plans" in rag.knowledge_base
        assert "policies" in rag.knowledge_base
    
    def test_retrieval(self):
        """Test document retrieval"""
        rag = RAGPipeline()
        results = rag.retrieve("pricing plans")
        assert len(results) > 0
        assert any("Plan" in r or "price" in r.lower() for r in results)
    
    def test_simple_search(self):
        """Test fallback simple search"""
        rag = RAGPipeline()
        results = rag._simple_search("pricing")
        assert len(results) > 0


class TestIntentDetector:
    """Tests for intent detection"""
    
    def test_greeting_intent(self):
        """Test greeting intent detection"""
        detector = IntentDetector(llm=None)
        intent, confidence = detector.detect_intent("Hi there!")
        assert intent == UserIntent.CASUAL_GREETING
        assert confidence > 0
    
    def test_product_inquiry_intent(self):
        """Test product inquiry intent detection"""
        detector = IntentDetector(llm=None)
        intent, confidence = detector.detect_intent("What's your pricing?")
        assert intent == UserIntent.PRODUCT_INQUIRY
        assert confidence > 0
    
    def test_high_intent_detection(self):
        """Test high-intent lead detection"""
        detector = IntentDetector(llm=None)
        intent, confidence = detector.detect_intent(
            "I want to sign up for the Pro plan for my YouTube channel"
        )
        assert intent == UserIntent.HIGH_INTENT_LEAD
        assert confidence > 0.7


class TestLeadValidator:
    """Tests for lead validation"""
    
    def test_valid_lead(self):
        """Test validation of valid lead"""
        is_valid, error = LeadValidator.validate_all(
            "John Doe", "john@example.com", "YouTube"
        )
        assert is_valid
        assert error == ""
    
    def test_invalid_email(self):
        """Test invalid email detection"""
        is_valid, error = LeadValidator.validate_all(
            "John Doe", "invalid-email", "YouTube"
        )
        assert not is_valid
        assert "email" in error.lower()
    
    def test_invalid_platform(self):
        """Test invalid platform detection"""
        is_valid, error = LeadValidator.validate_all(
            "John Doe", "john@example.com", "UnknownPlatform"
        )
        assert not is_valid
        assert "platform" in error.lower()
    
    def test_invalid_name(self):
        """Test invalid name detection"""
        is_valid, error = LeadValidator.validate_all(
            "J", "john@example.com", "YouTube"
        )
        assert not is_valid
        assert "name" in error.lower()


class TestLeadCapture:
    """Tests for lead capture"""
    
    def test_successful_capture(self):
        """Test successful lead capture"""
        result = mock_lead_capture("John Doe", "john@example.com", "YouTube")
        assert result["success"]
        assert "lead_id" in result["data"]
        assert result["data"]["name"] == "John Doe"
    
    def test_failed_capture_missing_fields(self):
        """Test lead capture with missing fields"""
        result = mock_lead_capture("", "", "")
        assert not result["success"]
        assert "error" in result


class TestConversationState:
    """Tests for conversation state management"""
    
    def test_initial_state(self):
        """Test initial state creation"""
        state = ConversationState()
        assert state.turn_count == 0
        assert state.current_state == AgentState.GREETING
        assert len(state.messages) == 0
        assert state.lead_collection_step == 0
    
    def test_message_addition(self):
        """Test adding messages to state"""
        state = ConversationState()
        state.messages.append({"role": "user", "content": "Hello"})
        assert len(state.messages) == 1
        assert state.messages[0]["role"] == "user"


# Integration tests (requires LLM configuration)
class TestAgentIntegration:
    """Integration tests for the complete agent"""
    
    @pytest.mark.skip(reason="Requires LLM API configuration")
    def test_complete_conversation_flow(self):
        """Test a complete conversation from greeting to lead capture"""
        from agent.main import get_llm
        
        llm = get_llm()
        agent = AutoStreamAgent(llm=llm)
        
        # Test conversation flow
        messages = [
            ("Hi, what's your pricing?", UserIntent.PRODUCT_INQUIRY),
            ("I want to sign up for your Pro plan", UserIntent.HIGH_INTENT_LEAD),
            ("John Doe", None),  # Name response
            ("john@example.com", None),  # Email response
            ("YouTube", None),  # Platform response
        ]
        
        for user_msg, expected_intent in messages:
            response = agent.chat(user_msg)
            assert response is not None
            assert len(response) > 0
        
        # Check lead was captured
        assert agent.state.lead_name == "John Doe"
        assert agent.state.lead_email == "john@example.com"
        assert agent.state.lead_platform == "YouTube"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
