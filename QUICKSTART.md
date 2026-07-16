# Quick Start Guide - AutoStream AI Agent

## What is this project?

This is a **Conversational AI Agent** built for AutoStream, a fictional SaaS company offering video editing tools. The agent can:
- ✅ Understand what users want (intent detection)
- ✅ Answer questions about pricing and features (RAG)
- ✅ Identify buyers and capture their information (lead capture)

## 5-Minute Setup

### Step 1: Get API Key (2 minutes)
Choose ONE of these options:

**Option A: OpenAI (Recommended)**
- Go to https://platform.openai.com/api/keys
- Create new API key
- Copy it

**Option B: Google Gemini**
- Go to https://makersuite.google.com/app/apikey
- Create API key
- Copy it

**Option C: Anthropic Claude**
- Go to https://console.anthropic.com/
- Create API key
- Copy it

### Step 2: Setup Project (3 minutes)
```bash
# 1. Navigate to project
cd ServiceHive_Assignment

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install packages
pip install -r requirements.txt

# 4. Create .env file
cp .env.example .env

# 5. Edit .env with your API key
# Windows: notepad .env
# Mac/Linux: nano .env
```

### Step 3: Run the Agent (Immediately!)
```bash
# Interactive mode
python -m agent.main

# Or see a demo
python -m agent.main demo
```

## What Happens When You Run It?

### Demo Mode (`python -m agent.main demo`)
The agent will show you a complete conversation:
```
User (Turn 1): Hi, I'd like to know more about your pricing
Agent: Welcome to AutoStream! Here are our pricing plans...

User (Turn 2): Can you tell me about the Pro plan?
Agent: The Pro plan costs $79/month and includes...

User (Turn 3): Sounds interesting! I create content for YouTube 
              and I'm ready to try it
Agent: Great! I'd love to help you get started...

User (Turn 4): My name is Sarah Johnson
Agent: Thanks Sarah! Could you please share your email?

User (Turn 5): sarah.johnson@email.com
Agent: Perfect! Which platform are you creating content for?

User (Turn 6): YouTube
Agent: ✓ Lead captured successfully!
```

### Interactive Mode (`python -m agent.main`)
You get a chat prompt where you can:
```
You: Hi, what's the cheapest plan?
Agent: Welcome! The Basic Plan costs $29/month...

You: That sounds good, I want to try it
Agent: Great! What's your name?

You: John Smith
Agent: Thanks John! What's your email?

You: john@example.com
Agent: Which platform do you create for?

You: TikTok
Agent: ✓ Lead captured!

You: history  # See all previous messages
You: reset    # Start a new conversation
You: quit     # Exit
```

## Key Features Explained

### 1. Intent Detection
The agent automatically understands what you want:
- **"Hi, how are you?"** → Casual greeting
- **"What's your pricing?"** → Product inquiry
- **"I want to buy now!"** → High-intent lead

### 2. Smart Answers (RAG)
When you ask about pricing/features, the agent:
1. Searches the knowledge base (`data/knowledge_base.json`)
2. Finds relevant information
3. Gives you an accurate answer

### 3. Automatic Lead Capture
When you show buying intent, the agent:
1. Asks for your name
2. Asks for your email
3. Asks for your platform
4. Captures the lead (prints success message)

## File Structure
```
project/
├── agent/main.py        ← Run this file
├── agent/agent.py       ← Core agent logic
├── agent/rag.py         ← Knowledge retrieval
├── agent/intent_detector.py  ← Intent classification
├── agent/tools.py       ← Lead capture
├── data/knowledge_base.json  ← AutoStream info
├── config.py            ← Settings
├── requirements.txt     ← Dependencies
├── .env                 ← Your API key (create this!)
└── README.md            ← Full documentation
```

## Troubleshooting

### "ModuleNotFoundError"
```bash
# Activate virtual environment
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows
```

### "API key not found"
```bash
# Edit .env file and add your API key
OPENAI_API_KEY=sk-xxx...
# or
GEMINI_API_KEY=xxx...
# or
ANTHROPIC_API_KEY=xxx...
```

### "Module not installed"
```bash
pip install -r requirements.txt
```

### Agent not working?
```bash
# Try the demo first
python -m agent.main demo

# If demo fails, check your API key is valid
# If it works, try interactive mode
python -m agent.main
```

## Understanding the Flow

```
User says something
         ↓
Agent detects intent (greeting/inquiry/lead)
         ↓
If it's just a question:
  → Search knowledge base
  → Answer with relevant info
         ↓
If user is ready to buy:
  → Ask for name
  → Ask for email
  → Ask for platform
  → Capture lead
  → Show success
         ↓
If max turns reached:
  → End conversation
```

## What's Inside knowledge_base.json?

```json
{
  "pricing_plans": [
    {
      "name": "Basic Plan",
      "price": "$29/month",
      "features": ["10 videos/month", "720p resolution", ...]
    },
    {
      "name": "Pro Plan",
      "price": "$79/month",
      "features": ["Unlimited videos", "4K resolution", ...]
    }
  ],
  "policies": {
    "refund_policy": "7-day money back",
    ...
  }
}
```

## Configuration Options

Edit `config.py` to change:
- `LLM_PROVIDER`: Which AI service (openai, gemini, anthropic)
- `LLM_MODEL`: Which model to use
- `MAX_CONVERSATION_TURNS`: How many messages before ending
- `INTENT_CONFIDENCE_THRESHOLD`: How sure the agent needs to be

## Next Steps

1. ✅ Run the demo: `python -m agent.main demo`
2. ✅ Try interactive mode: `python -m agent.main`
3. ✅ Read README.md for detailed documentation
4. ✅ Record your demo video for submission

## Tips for Demo Video

When recording your screen, show:
1. Agent answering a pricing question
2. Agent detecting when you're ready to buy
3. Agent asking for name, email, platform
4. Successful lead capture with confirmation

**Suggested demo questions:**
- "What do you offer?"
- "Tell me about the Pro plan"
- "I want to try it, I make YouTube videos"
- [Your name]
- [Your email]
- "YouTube"

---

**Ready to go?** Run: `python -m agent.main demo`
