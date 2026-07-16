# Deployment Guide - AutoStream Agent

This guide covers deploying the AutoStream Agent to various platforms.

## Table of Contents
1. [Local Development](#local-development)
2. [WhatsApp Integration](#whatsapp-integration)
3. [Web API (Flask/FastAPI)](#web-api-flaskfastapi)
4. [Cloud Deployment](#cloud-deployment)
5. [Docker Deployment](#docker-deployment)

## Local Development

### Prerequisites
- Python 3.9+
- Git
- Virtual environment

### Setup
```bash
# Clone repository
git clone <repo-url>
cd ServiceHive_Assignment

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with your API key

# Run agent
python -m agent.main
```

## WhatsApp Integration

### Architecture
```
WhatsApp User
    ↓
WhatsApp Business API
    ↓
Webhook Handler (Flask)
    ↓
AutoStream Agent
    ↓
Lead Capture → Database
```

### Implementation

1. **Setup WhatsApp Business Account**
   - Register at https://www.whatsapp.com/business/
   - Get Phone Number ID and Access Token
   - Configure Webhook URL

2. **Create Webhook Handler**
```python
from flask import Flask, request, jsonify
import hmac
import hashlib
from agent.agent import AutoStreamAgent
from agent.main import get_llm

app = Flask(__name__)

# Store active conversations per user
conversations = {}
WEBHOOK_VERIFY_TOKEN = "your_verify_token"
WEBHOOK_SECRET = "your_webhook_secret"

# Initialize agent
llm = get_llm()
base_agent = AutoStreamAgent(llm=llm)

@app.route('/webhook/whatsapp', methods=['GET', 'POST'])
def whatsapp_webhook():
    if request.method == 'GET':
        verify_token = request.args.get('hub.verify_token')
        challenge = request.args.get('hub.challenge')
        
        if verify_token == WEBHOOK_VERIFY_TOKEN:
            return challenge
        return 'Invalid token', 403
    
    # Verify signature
    signature = request.headers.get('X-Hub-Signature-256', '')
    if not verify_signature(request.get_data(), signature, WEBHOOK_SECRET):
        return 'Unauthorized', 401
    
    # Process incoming message
    try:
        data = request.json
        message_data = data['entry'][0]['changes'][0]['value']
        
        if 'messages' in message_data:
            message = message_data['messages'][0]
            sender = message['from']
            text = message['text']['body']
            
            # Get or create agent for this user
            if sender not in conversations:
                conversations[sender] = AutoStreamAgent(llm=llm)
            
            agent = conversations[sender]
            
            # Get response from agent
            response = agent.chat(text)
            
            # Send response back
            send_whatsapp_message(sender, response)
        
        return jsonify({'status': 'ok'}), 200
    
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': str(e)}), 500

def verify_signature(body, signature, secret):
    """Verify webhook signature"""
    expected = 'sha256=' + hmac.new(
        secret.encode(),
        body,
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(signature, expected)

def send_whatsapp_message(recipient, message):
    """Send message via WhatsApp API"""
    import requests
    import os
    
    headers = {
        'Authorization': f'Bearer {os.getenv("WHATSAPP_ACCESS_TOKEN")}',
        'Content-Type': 'application/json'
    }
    
    payload = {
        'messaging_product': 'whatsapp',
        'to': recipient,
        'type': 'text',
        'text': {'body': message}
    }
    
    response = requests.post(
        f'https://graph.instagram.com/v18.0/{os.getenv("WHATSAPP_PHONE_ID")}/messages',
        headers=headers,
        json=payload
    )
    return response.json()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
```

3. **Deploy to Heroku**
```bash
heroku login
heroku create autostream-agent
heroku config:set OPENAI_API_KEY=sk-...
git push heroku main
```

## Web API (Flask/FastAPI)

### FastAPI Implementation
```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from agent.agent import AutoStreamAgent
from agent.main import get_llm

app = FastAPI()

class ChatRequest(BaseModel):
    user_id: str
    message: str

class ChatResponse(BaseModel):
    response: str
    intent: str
    confidence: float

# Store agents per user session
agents = {}

@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        # Get or create agent for user
        if request.user_id not in agents:
            llm = get_llm()
            agents[request.user_id] = AutoStreamAgent(llm=llm)
        
        agent = agents[request.user_id]
        response = agent.chat(request.message)
        
        return ChatResponse(
            response=response,
            intent=agent.state.user_intent.value if agent.state.user_intent else "unknown",
            confidence=agent.state.intent_confidence
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/history/{user_id}")
async def get_history(user_id: str):
    if user_id not in agents:
        raise HTTPException(status_code=404, detail="User session not found")
    
    return {"history": agents[user_id].get_conversation_history()}

@app.post("/reset/{user_id}")
async def reset_conversation(user_id: str):
    if user_id in agents:
        agents[user_id].reset()
    return {"status": "reset"}
```

### Run FastAPI
```bash
pip install fastapi uvicorn
uvicorn web_api:app --reload
```

## Cloud Deployment

### Google Cloud Run
```bash
# Create Dockerfile
cat > Dockerfile << EOF
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "-m", "agent.main"]
EOF

# Deploy
gcloud run deploy autostream-agent \
  --source . \
  --platform managed \
  --region us-central1 \
  --set-env-vars OPENAI_API_KEY=sk-...
```

### AWS Lambda
```python
from agent.agent import AutoStreamAgent
from agent.main import get_llm

agent = AutoStreamAgent(llm=get_llm())

def lambda_handler(event, context):
    user_message = event.get('message')
    response = agent.chat(user_message)
    
    return {
        'statusCode': 200,
        'body': {'response': response}
    }
```

## Docker Deployment

### Dockerfile
```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create non-root user
RUN useradd -m -u 1000 appuser
USER appuser

# Expose port
EXPOSE 5000

# Run application
CMD ["python", "-m", "agent.main"]
```

### docker-compose.yml
```yaml
version: '3.8'

services:
  agent:
    build: .
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - LLM_MODEL=gpt-4o-mini
    ports:
      - "5000:5000"
    volumes:
      - ./data:/app/data
```

### Run Docker
```bash
docker build -t autostream-agent .
docker run -e OPENAI_API_KEY=sk-... autostream-agent
```

## Environment Variables

### Required
```
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
OPENAI_API_KEY=sk-...  # Or GEMINI_API_KEY or ANTHROPIC_API_KEY
```

### Optional
```
LLM_TEMPERATURE=0.7
MAX_CONVERSATION_TURNS=6
INTENT_CONFIDENCE_THRESHOLD=0.7
```

### WhatsApp Only
```
WHATSAPP_ACCESS_TOKEN=...
WHATSAPP_PHONE_ID=...
WEBHOOK_VERIFY_TOKEN=...
WEBHOOK_SECRET=...
```

## Monitoring & Logging

### Basic Logging
```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

logger.info(f"User message: {user_message}")
logger.info(f"Agent response: {response}")
logger.warning(f"Low confidence: {confidence}")
```

### Production Logging (Sentry)
```python
import sentry_sdk

sentry_sdk.init(
    dsn="https://...@sentry.io/...",
    tracesSampleRate=1.0
)
```

## Performance Optimization

### Caching
```python
from functools import lru_cache

@lru_cache(maxsize=128)
def get_knowledge_base():
    return RAGPipeline()
```

### Load Balancing
```
nginx → Agent Service 1
     → Agent Service 2
     → Agent Service 3
```

## Security Considerations

1. **API Key Management**
   - Use environment variables
   - Rotate regularly
   - Use separate keys per environment

2. **Data Protection**
   - Encrypt sensitive data
   - Use HTTPS only
   - Implement rate limiting

3. **Input Validation**
   - Validate all user inputs
   - Sanitize messages
   - Check for injection attacks

## Troubleshooting

### High Latency
- Check API provider delays
- Optimize vector store
- Use caching

### Token Limits Exceeded
- Summarize conversation history
- Reduce context size
- Implement sliding window

### Memory Issues
- Use sessions per user
- Implement cleanup
- Monitor resource usage

---

**Need Help?** Refer to README.md or check examples.py for code samples.
