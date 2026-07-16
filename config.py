import os
from dotenv import load_dotenv

load_dotenv()

# LLM Configuration
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")  # openai, gemini, anthropic
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

# Agent Configuration
MAX_CONVERSATION_TURNS = 6
KNOWLEDGE_BASE_PATH = "data/knowledge_base.json"

# Intent Thresholds
INTENT_CONFIDENCE_THRESHOLD = 0.7

# Lead Capture Requirements
REQUIRED_LEAD_FIELDS = ["name", "email", "platform"]
