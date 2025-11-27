# 🚀 Master RAG Agent - Cloud Run Deployment Guide

This guide walks you through deploying the Master RAG Agent to Google Cloud Run, applying all the lessons learned from the `policy_reader` deployment.

## 📋 Table of Contents
1. [Prerequisites](#prerequisites)
2. [Quick Start](#quick-start)
3. [Deployment Architecture](#deployment-architecture)
4. [Step-by-Step Deployment](#step-by-step-deployment)
5. [Testing the Deployment](#testing-the-deployment)
6. [Key Implementation Details](#key-implementation-details)
7. [Troubleshooting](#troubleshooting)
8. [Monitoring & Maintenance](#monitoring--maintenance)

---

## Prerequisites

### Required Tools
- **gcloud CLI**: [Install here](https://cloud.google.com/sdk/docs/install)
- **Google Cloud Project**: With billing enabled
- **Python 3.11+**: For local testing

### Required Permissions
You need the following GCP roles:
- `Cloud Run Admin`
- `Cloud Build Editor`
- `Storage Admin`
- `Vertex AI User`

### Enable Required APIs
```bash
gcloud services enable \
    cloudbuild.googleapis.com \
    run.googleapis.com \
    artifactregistry.googleapis.com \
    aiplatform.googleapis.com \
    containerregistry.googleapis.com
```

---

## Quick Start

### 1. Set Environment Variables

```bash
export GOOGLE_CLOUD_PROJECT="your-project-id"
export GOOGLE_CLOUD_LOCATION="us-central1"
```

### 2. Deploy

```bash
cd /path/to/adk-rag-agent-main/master_rag_agent
./deploy.sh
```

That's it! The script will:
- ✅ Build the Docker image
- ✅ Deploy to Cloud Run
- ✅ Configure environment variables
- ✅ Display the service URL and usage instructions

---

## Deployment Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                    Google Cloud Run                          │
│  ┌───────────────────────────────────────────────────────┐  │
│  │            Master RAG Agent Container                 │  │
│  │                                                       │  │
│  │  ┌─────────────┐                                    │  │
│  │  │  Flask API  │ ← HTTP Requests                   │  │
│  │  └──────┬──────┘                                    │  │
│  │         │                                           │  │
│  │         ├─→ Session Manager (Auth + Roles)         │  │
│  │         │                                           │  │
│  │         ├─→ InMemoryRunner                         │  │
│  │         │     └─→ Orchestrator Agent               │  │
│  │         │           ├─→ Corpus Manager (admin)     │  │
│  │         │           └─→ Query Agent (user/admin)   │  │
│  │         │                                           │  │
│  │         └─→ Vertex AI RAG (via google-genai)      │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Key Design Patterns (from policy_reader learnings)

1. **Environment Variables First**: Set `GOOGLE_GENAI_USE_VERTEXAI=1` BEFORE any imports
2. **Lazy Loading**: Agent runner created on first request, not at module load time
3. **InMemoryRunner**: Full conversational capabilities matching `adk web`
4. **Role-Based State Injection**: User role passed via ADK session state to tool context
5. **Proper Event Filtering**: Only collect complete (non-partial) events from orchestrator

---

## Step-by-Step Deployment

### Step 1: Authenticate with Google Cloud

```bash
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
```

### Step 2: Test Locally (Optional but Recommended)

#### Test with ADK Web
```bash
cd /path/to/adk-rag-agent-main
export GOOGLE_CLOUD_PROJECT="your-project-id"
export GOOGLE_CLOUD_LOCATION="us-central1"
export USER_ROLE="admin"

adk web master_rag_agent --port 8000
```

#### Test with Debug Script
```bash
python master_rag_agent/debug_agent.py
```

#### Test the Flask Server Locally
```bash
python -m master_rag_agent.server
```

Then test with curl:
```bash
# Create admin session
curl -X POST http://localhost:8080/session \
  -H 'Content-Type: application/json' \
  -d '{"user_id": "admin1", "user_role": "admin"}'

# Use the returned token
TOKEN="<your-token-here>"

# Test query
curl -X POST http://localhost:8080/query \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"query": "List all corpora"}'
```

### Step 3: Deploy to Cloud Run

```bash
cd /path/to/adk-rag-agent-main/master_rag_agent
./deploy.sh
```

The script will:
1. Validate environment variables
2. Check authentication
3. Enable required APIs
4. Build the Docker image using Cloud Build
5. Deploy to Cloud Run
6. Display the service URL

### Step 4: Verify Deployment

```bash
# Get service URL
SERVICE_URL=$(gcloud run services describe master-rag-agent \
  --region us-central1 \
  --format 'value(status.url)')

# Health check
curl $SERVICE_URL/health

# Should return: {"status": "healthy", "service": "master_rag_agent"}
```

---

## Testing the Deployment

### Test Scenario 1: Admin User (Full Access)

```bash
# Create admin session
ADMIN_RESPONSE=$(curl -s -X POST $SERVICE_URL/session \
  -H 'Content-Type: application/json' \
  -d '{"user_id": "admin1", "user_role": "admin"}')

ADMIN_TOKEN=$(echo $ADMIN_RESPONSE | jq -r '.session_token')
echo "Admin Token: $ADMIN_TOKEN"

# List corpora (should work)
curl -X POST $SERVICE_URL/query \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{"query": "List all available corpora"}'

# Create corpus (should work)
curl -X POST $SERVICE_URL/query \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{"query": "Create a new corpus called test_corpus"}'
```

### Test Scenario 2: Regular User (Query-Only)

```bash
# Create user session
USER_RESPONSE=$(curl -s -X POST $SERVICE_URL/session \
  -H 'Content-Type: application/json' \
  -d '{"user_id": "user1", "user_role": "user"}')

USER_TOKEN=$(echo $USER_RESPONSE | jq -r '.session_token')
echo "User Token: $USER_TOKEN"

# Try to list corpora (should be denied)
curl -X POST $SERVICE_URL/query \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $USER_TOKEN" \
  -d '{"query": "List all corpora"}'
# Expected: Permission denied message

# Try to create corpus (should be denied)
curl -X POST $SERVICE_URL/query \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $USER_TOKEN" \
  -d '{"query": "Create a corpus called test"}'
# Expected: Permission denied message

# Query documents (should work if corpus exists)
curl -X POST $SERVICE_URL/query \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $USER_TOKEN" \
  -d '{"query": "What information is in the documents?"}'
```

### Test Scenario 3: Session Management

```bash
# Logout (delete session)
curl -X DELETE $SERVICE_URL/session \
  -H "Authorization: Bearer $ADMIN_TOKEN"

# Try to use the token again (should fail)
curl -X POST $SERVICE_URL/query \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{"query": "List corpora"}'
# Expected: Invalid session token error
```

---

## Key Implementation Details

### 1. Environment Variable Setup (Critical!)

From `Finally_Deployed.md` learnings:

```python
# In server.py - BEFORE any imports
import os
from dotenv import load_dotenv
load_dotenv()

# Tell google-genai to use Vertex AI
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "1"
os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
os.environ["GOOGLE_CLOUD_LOCATION"] = location

# NOW import google.adk and google.genai
from google.adk.runners import InMemoryRunner
from google.genai import types
```

**Why this matters**: The `google-genai` library (used by ADK) needs these env vars set BEFORE it's imported, or it won't know to use Vertex AI.

### 2. Lazy Loading Pattern

```python
_agent_runner = None

def get_agent_runner():
    """Get or create the agent runner."""
    global _agent_runner
    if _agent_runner is None:
        from master_rag_agent.orchestrator_agent import orchestrator_agent
        _agent_runner = InMemoryRunner(agent=orchestrator_agent, app_name="MasterRagServer")
    return _agent_runner
```

**Why this matters**: Ensures the agent is created AFTER Vertex AI is initialized, preventing initialization order issues.

### 3. Role-Based Authorization via State Injection

```python
# Create ADK session with role information in state
session_state = {
    "user_id": user_id,
    "user_role": user_role,  # ← Injected into tool context
    "user_email": user_email,
}

runner.session_service.create_session(
    app_name="MasterRagServer",
    user_id=user_id,
    session_id=session_id,
    state=session_state  # ← Passed to tools via tool_context
)
```

**Why this matters**: Tools access `tool_context.state` to check user permissions via the authorization decorator.

### 4. Event Collection (Correct Pattern)

```python
for event in runner.run(...):
    # Skip partial events
    if event.partial is True:
        continue
    
    # Only collect from orchestrator
    if event.author == "MasterRagOrchestrator" and event.content:
        for part in event.content.parts:
            if hasattr(part, 'text') and part.text:
                answer_parts.append(part.text)
```

**Why this matters**: From `Finally_Deployed.md` - must filter partial events and collect only complete responses from the main agent.

### 5. InMemoryRunner Usage

```python
runner = InMemoryRunner(agent=orchestrator_agent, app_name="MasterRagServer")
```

**Why this matters**: Provides the same full conversational experience as `adk web`, unlike direct tool calls.

---

## Troubleshooting

### Problem: "Missing key inputs argument" Error

**Symptoms**: Agent fails with error about missing API key or Vertex AI config

**Solution**:
1. Verify `GOOGLE_GENAI_USE_VERTEXAI=1` is set BEFORE imports in `server.py`
2. Check that `GOOGLE_CLOUD_PROJECT` and `GOOGLE_CLOUD_LOCATION` environment variables are set in Cloud Run

```bash
# Check Cloud Run env vars
gcloud run services describe master-rag-agent \
  --region us-central1 \
  --format 'value(spec.template.spec.containers[0].env)'
```

### Problem: Agent Returns Generic Fallback Responses

**Symptoms**: Agent responds with "I wasn't able to generate a response"

**Solution**:
1. Check Cloud Run logs for exceptions
2. Verify event collection logic (must skip `partial=True` events)
3. Check that `event.author == "MasterRagOrchestrator"` matches your agent name

```bash
# View logs
gcloud run services logs tail master-rag-agent --region us-central1
```

### Problem: Authorization Always Denies

**Symptoms**: Even admin users get "Permission denied"

**Solution**:
1. Verify ADK session state includes `user_role`
2. Check that `tool_context` is properly passed to tools
3. Verify the decorator uses `**kwargs` to extract `tool_context`

```python
# In auth.py decorator
def wrapper(*args, **kwargs):
    tool_context = kwargs.get('tool_context')  # ← Must extract from kwargs
    # ...
```

### Problem: 503 Service Unavailable

**Symptoms**: Cloud Run returns 503 errors

**Solution**:
1. Check Cloud Run logs for startup errors
2. Look for import errors or missing dependencies
3. Verify all files are copied in Dockerfile

```bash
# Read startup logs
gcloud run services logs read master-rag-agent \
  --region us-central1 \
  --limit 100
```

### Problem: Container Build Fails

**Symptoms**: `gcloud builds submit` fails

**Solution**:
1. Check Dockerfile syntax
2. Verify all files referenced exist
3. Check requirements.txt for conflicting versions

```bash
# Test build locally
docker build -t test-master-rag-agent .
```

---

## Monitoring & Maintenance

### View Logs

```bash
# Live logs
gcloud run services logs tail master-rag-agent \
  --region us-central1 \
  --project YOUR_PROJECT_ID

# Recent logs
gcloud run services logs read master-rag-agent \
  --region us-central1 \
  --limit 100
```

### Check Service Status

```bash
gcloud run services describe master-rag-agent \
  --region us-central1 \
  --format yaml
```

### Update Environment Variables

```bash
gcloud run services update master-rag-agent \
  --region us-central1 \
  --set-env-vars "NEW_VAR=value"
```

### Scale Configuration

```bash
gcloud run services update master-rag-agent \
  --region us-central1 \
  --min-instances 1 \
  --max-instances 20 \
  --memory 4Gi \
  --cpu 4
```

### Redeploy After Code Changes

```bash
cd /path/to/adk-rag-agent-main/master_rag_agent
./deploy.sh
```

### Delete Service

```bash
gcloud run services delete master-rag-agent \
  --region us-central1 \
  --project YOUR_PROJECT_ID
```

---

## Cost Optimization

### Development
- **Min instances**: 0 (scales to zero)
- **Memory**: 2Gi
- **CPU**: 2

### Production
- **Min instances**: 1-2 (for faster response)
- **Memory**: 4Gi
- **CPU**: 4
- **Consider**: Cloud Run concurrency settings

### Vertex AI Costs
- RAG corpus storage
- Embedding generation
- Query processing

Monitor costs in [Cloud Console Billing](https://console.cloud.google.com/billing)

---

## Security Best Practices

### 1. Use Authenticated Endpoints (Production)

```bash
# Deploy with authentication required
gcloud run services update master-rag-agent \
  --no-allow-unauthenticated \
  --region us-central1
```

### 2. Use Secret Manager for Sensitive Data

```bash
# Create secret
echo -n "sensitive-value" | gcloud secrets create my-secret --data-file=-

# Update Cloud Run to use secret
gcloud run services update master-rag-agent \
  --update-secrets=MY_SECRET=my-secret:latest \
  --region us-central1
```

### 3. Use Redis for Session Storage (Production)

For production with multiple instances, use Redis instead of in-memory sessions:

```python
# Install: pip install redis
import redis
redis_client = redis.from_url(os.environ.get("REDIS_URL"))
```

---

## Production Checklist

- [ ] Enable authentication on Cloud Run endpoint
- [ ] Use Redis for session storage
- [ ] Set up proper monitoring and alerting
- [ ] Configure appropriate instance scaling
- [ ] Set up backup for critical data
- [ ] Implement rate limiting per user
- [ ] Set up proper logging
- [ ] Configure VPC if needed
- [ ] Review and optimize costs
- [ ] Set up CI/CD for automated deployments

---

## Additional Resources

- [ADK Documentation](https://github.com/google/genai-adk)
- [Cloud Run Documentation](https://cloud.google.com/run/docs)
- [Vertex AI RAG Documentation](https://cloud.google.com/vertex-ai/docs/generative-ai/model-reference/rag-api)
- [Finally_Deployed.md](../policy_reader/Finally_Deployed.md) - Detailed learnings

---

**Made with lessons learned from real deployment experience** 🚀

*Key Lesson: Always set environment variables BEFORE importing google-genai or google-adk modules!*

