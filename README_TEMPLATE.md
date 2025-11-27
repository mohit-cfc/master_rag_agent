# 🎯 Master RAG Agent - Remote Template

[![ADK Version](https://img.shields.io/badge/google--adk-0.5.0-blue)](https://github.com/google/genai-adk)
[![Python](https://img.shields.io/badge/python-3.11+-green)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-Apache%202.0-orange)](LICENSE)

Production-ready hierarchical multi-agent RAG system with role-based authorization for Vertex AI.

## 🌟 Features

- **🎯 Orchestrator Pattern**: Main orchestrator delegates to specialized sub-agents
- **🔐 Role-Based Authorization**: Admin (full access) vs User (query-only)
- **📚 Corpus Management**: Create, delete, list corpora; add/delete documents
- **🔍 Smart Querying**: RAG-powered document search and Q&A
- **🚀 Production-Ready**: Flask API, Cloud Run deployment, session auth
- **🐳 Containerized**: Docker + Cloud Build ready
- **📊 Multi-Agent**: Specialized agents for different tasks

## 🚀 Quick Start

### Create Your Own RAG Agent

```bash
# Create your agent instance from this template
uvx agent-starter-pack create my-rag-agent \
  -a github.com/YOUR_USERNAME/master-rag-agent-template

cd my-rag-agent
```

### Configure for Your Use Case

```bash
# Copy and edit environment variables
cp env.example .env

# Edit .env and set:
# - GOOGLE_CLOUD_PROJECT (your GCP project)
# - GOOGLE_CLOUD_LOCATION (where your corpora are)
# - Other settings as needed
```

### Deploy to Cloud Run

```bash
# Set environment variables
export GOOGLE_CLOUD_PROJECT="your-project-id"
export GOOGLE_CLOUD_LOCATION="asia-south1"  # Or your region

# Deploy!
./deploy.sh
```

That's it! Your agent is now running on Cloud Run! 🎉

## 📋 What You Get

### Included Components

1. **Orchestrator Agent** - Routes requests to specialized sub-agents
2. **Corpus Manager Agent** - Handles corpus and document management
3. **Query Agent** - Handles document querying and Q&A
4. **Authorization System** - Role-based permissions
5. **Flask API Server** - REST API with authentication
6. **Cloud Run Deployment** - Automated deployment scripts
7. **Comprehensive Documentation** - Guides for deployment and testing

### Agent Architecture

```
┌─────────────────────────────────────────┐
│         Orchestrator Agent              │
│    (Routes based on user intent)        │
└───────────┬─────────────────────────────┘
            │
    ┌───────┴───────┐
    │               │
    ▼               ▼
┌─────────┐   ┌──────────┐
│ Corpus  │   │  Query   │
│ Manager │   │  Agent   │
│         │   │          │
│ Admin   │   │ All Users│
│ Only    │   │          │
└─────────┘   └──────────┘
```

## 🔐 Role-Based Access Control

### Admin Role
- ✅ Create/delete corpora
- ✅ Add/delete documents
- ✅ List all corpora
- ✅ Query documents

### User Role
- ✅ Query documents
- ❌ Cannot create/delete/list corpora
- ❌ Cannot add/delete documents

## 📖 API Usage

### 1. Create a Session

**Admin Session:**
```bash
curl -X POST https://your-service-url.run.app/session \
  -H 'Content-Type: application/json' \
  -d '{"user_id": "admin1", "user_role": "admin"}'
```

**User Session:**
```bash
curl -X POST https://your-service-url.run.app/session \
  -H 'Content-Type: application/json' \
  -d '{"user_id": "user1", "user_role": "user"}'
```

### 2. Query the Agent

```bash
# Save your token
TOKEN="your-session-token-here"

# Make queries
curl -X POST https://your-service-url.run.app/query \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"query": "List all available corpora"}'
```

### 3. Logout

```bash
curl -X DELETE https://your-service-url.run.app/session \
  -H "Authorization: Bearer $TOKEN"
```

## ⚙️ Configuration

### Environment Variables

Edit `.env` file:

```bash
# Google Cloud Configuration (Required)
GOOGLE_CLOUD_PROJECT="your-project-id"
GOOGLE_CLOUD_LOCATION="asia-south1"

# Optional: Default corpus settings
# DEFAULT_CORPUS="your-corpus-name"
# DEFAULT_EMBEDDING_MODEL="text-embedding-004"

# Session Configuration
SESSION_EXPIRY_HOURS=24
DAILY_QUERY_LIMIT=100

# For local testing
USER_ROLE=admin
USER_ID=test_user
USER_EMAIL=test@example.com
```

## 🧪 Local Testing

### Test with ADK Web (Recommended)

```bash
# Test as admin
export USER_ROLE=admin
adk web master_rag_agent --port 8000

# Visit http://localhost:8000
```

### Test with Flask Server

```bash
# Start the server locally
python -m master_rag_agent.server

# In another terminal, test the API
curl http://localhost:8080/health
```

### Test with Debug Script

```bash
python master_rag_agent/debug_agent.py
```

## 📁 Project Structure

```
master_rag_agent/
├── pyproject.toml              # Template configuration
├── env.example                 # Configuration template
│
├── server.py                   # Flask API server
├── Dockerfile                  # Container configuration
├── deploy.sh                   # Cloud Run deployment script
├── requirements.txt            # Python dependencies
│
├── agent.py                    # ADK agent export
├── orchestrator_agent.py       # Main orchestrator
├── config.py                   # Configuration
├── auth.py                     # Authorization system
│
├── sub_agents/
│   ├── corpus_manager_agent.py # Admin operations
│   └── query_agent.py          # Query operations
│
├── tools/
│   ├── create_corpus.py        # @requires_permission('corpus.create')
│   ├── delete_corpus.py        # @requires_permission('corpus.delete')
│   ├── list_corpora.py         # @requires_permission('corpus.list')
│   ├── add_data.py             # @requires_permission('document.add')
│   ├── delete_document.py      # @requires_permission('document.delete')
│   └── rag_query.py            # @requires_permission('document.query')
│
└── Documentation/
    ├── DEPLOYMENT.md           # Deployment guide
    ├── AUTHORIZATION.md        # Authorization details
    └── TESTING_GUIDE.md        # Testing instructions
```

## 🎓 Documentation

- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Complete deployment guide
- **[AUTHORIZATION.md](AUTHORIZATION.md)** - Role-based access control
- **[TESTING_GUIDE.md](TESTING_GUIDE.md)** - Testing and validation
- **[QUICK_DEPLOY.md](QUICK_DEPLOY.md)** - Quick reference
- **[DEPLOYMENT_FIXED.md](DEPLOYMENT_FIXED.md)** - Deployment learnings
- **[CRITICAL_FIX.md](CRITICAL_FIX.md)** - Important multi-agent fix

## 🔧 Customization

### For Different Corpora

Each user can configure their instance for different corpora by editing `.env`:

```bash
# User A - Finance Department
GOOGLE_CLOUD_PROJECT="finance-project"
# Uses finance_corpus, finance_documents

# User B - HR Department  
GOOGLE_CLOUD_PROJECT="hr-project"
# Uses hr_corpus, hr_documents
```

### For Different Regions

```bash
# Europe
GOOGLE_CLOUD_LOCATION="europe-west1"

# Asia
GOOGLE_CLOUD_LOCATION="asia-south1"

# US
GOOGLE_CLOUD_LOCATION="us-central1"
```

## 🏗️ Development

### Prerequisites

- Python 3.11+
- Google Cloud SDK (`gcloud`)
- Vertex AI API enabled
- RAG corpora created in your project

### Install Dependencies

```bash
pip install -e .
# Or with uv:
uv pip install -e .
```

### Run Tests

```bash
pytest tests/
```

## 🚨 Important Notes

### Multi-Agent Event Collection

This template uses a **hierarchical multi-agent system**. When deploying, ensure `server.py` collects events from ALL agents:

```python
agent_names = ["MasterRagOrchestrator", "CorpusManagerAgent", "QueryAgent"]
```

See [CRITICAL_FIX.md](CRITICAL_FIX.md) for details.

### Required Dependencies

The template requires `Deprecated>=1.2.14` which is a dependency of `google-adk` but not always auto-installed. It's explicitly listed in `pyproject.toml`.

### Region Matching

Deploy your agent in the **same region as your RAG corpora** for optimal performance and to avoid cross-region issues.

## 🤝 Contributing

This template is designed to be easily customizable. To create your own variant:

1. Fork this repository
2. Modify agent logic, tools, or authorization rules
3. Update `pyproject.toml` metadata
4. Push to your own repository
5. Share with others!

## 📝 License

Apache 2.0 - See LICENSE file

## 🆘 Support

- **Issues**: [GitHub Issues](https://github.com/YOUR_USERNAME/master-rag-agent-template/issues)
- **Documentation**: See `/Documentation` folder
- **Google ADK**: [Official Docs](https://github.com/google/genai-adk)
- **Agent Starter Pack**: [Official Guide](https://googlecloudplatform.github.io/agent-starter-pack/)

## 🌟 Example Use Cases

- **Enterprise Knowledge Base**: Different departments with separate corpora
- **Multi-Tenant RAG**: Different customers with isolated data
- **Document Management**: Org-wide document Q&A with role-based access
- **Compliance & Legal**: Restricted access to sensitive document corpora

---

**Created with ❤️ using Google ADK and Agent Starter Pack**

*Deploy once, duplicate easily, scale infinitely!* 🚀

