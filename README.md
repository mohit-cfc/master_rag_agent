# 🎯 Master RAG Agent Template

[![ADK Version](https://img.shields.io/badge/google--adk-1.19.0-blue)](https://github.com/google/genai-adk)
[![Python](https://img.shields.io/badge/python-3.11+-green)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-Apache%202.0-orange)](LICENSE)

Production-ready multi-agent RAG system with role-based authorization for Vertex AI.

## 🌟 Features

- **🎯 Hierarchical Multi-Agent System** - Orchestrator delegates to specialized sub-agents
- **🔐 Role-Based Authorization** - Admin (full access) vs User (query-only)
- **📚 Corpus Management** - Create, delete, list corpora; add/remove documents
- **🔍 Smart Document Querying** - RAG-powered search and Q&A
- **🚀 Production-Ready** - Flask API, Cloud Run deployment, session management
- **⚙️ Centralized Configuration** - All settings in one place (`config.py`)
- **🐳 Containerized** - Docker + Cloud Build ready

## 🚀 Quick Start

### From GitHub Template

```bash
# Create your instance from this template
uvx agent-starter-pack create my_rag_agent \
  -a github.com/mohit-cfc/master_rag_agent

cd my_rag_agent
```

### Configure

```bash
# Copy environment template
cp env.example .env

# Edit .env - Set these REQUIRED values:
nano .env
```

**Minimum Required Configuration:**
- `GOOGLE_CLOUD_PROJECT` - Your GCP project ID
- `GOOGLE_CLOUD_LOCATION` - Region where your corpora are (e.g., `asia-south1`)
- `USER_ROLE` - For local testing: `admin` or `user`

### Install & Test Locally

```bash
# Install dependencies
make install

# Test with ADK web playground
make playground
```

Visit `http://localhost:8501` and try:
- **"List all corpora"** (admin only)
- **"Create a corpus called test_corpus"** (admin only)
- **"Query about [your topic]"** (all users)

### Deploy to Cloud Run

```bash
export GOOGLE_CLOUD_PROJECT="your-project-id"
export GOOGLE_CLOUD_LOCATION="asia-south1"
make deploy
```

## ⚙️ Customization

### 📝 config.py - Your Main Configuration File

**This is where you customize the agent!** Edit `config.py` to change:

#### 1. Agent Models
```python
ORCHESTRATOR_MODEL = "gemini-2.0-flash-exp"
CORPUS_MANAGER_MODEL = "gemini-2.0-flash-exp"
QUERY_AGENT_MODEL = "gemini-2.0-flash-exp"
```

#### 2. System Instructions
Customize how each agent behaves:
```python
ORCHESTRATOR_INSTRUCTION = """Your custom orchestrator prompt..."""
CORPUS_MANAGER_INSTRUCTION = """Your custom corpus manager prompt..."""
QUERY_AGENT_INSTRUCTION = """Your custom query agent prompt..."""
```

#### 3. Permissions & Roles
Add custom roles for your organization:
```python
ROLE_PERMISSIONS = {
    'user': { 'document.query': True, ... },
    'admin': { 'corpus.create': True, ... },
    # Add your custom roles:
    'analyst': {
        'corpus.list': True,
        'document.query': True,
        # ...
    }
}
```

#### 4. RAG Settings
```python
DEFAULT_TOP_K = 5  # Number of chunks to retrieve
DEFAULT_DISTANCE_THRESHOLD = 0.3  # Similarity threshold
DEFAULT_EMBEDDING_MODEL = "text-embedding-004"
```

#### 5. Server Settings
```python
SESSION_EXPIRY_HOURS = 24
DAILY_QUERY_LIMIT = 100
SERVER_PORT = 8080
```

**That's it!** No need to touch agent code - everything is in `config.py`! 🎉

## 📖 Documentation

- **[TEMPLATE_USAGE.md](TEMPLATE_USAGE.md)** - Detailed usage examples
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Deployment guide & troubleshooting
- **[AUTHORIZATION.md](AUTHORIZATION.md)** - Role-based access control details
- **[DEPLOYMENT_READY.md](DEPLOYMENT_READY.md)** - Pre-deployment checklist
- **[DEPLOYMENT_SUCCESS.md](DEPLOYMENT_SUCCESS.md)** - Post-deployment guide
- **[DEPLOYMENT_FIXED.md](DEPLOYMENT_FIXED.md)** - Common fixes & learnings

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│      Orchestrator Agent                 │
│   (Routes based on user intent)         │
└───────────┬─────────────────────────────┘
            │
    ┌───────┴───────┐
    │               │
    ▼               ▼
┌─────────┐   ┌──────────┐
│ Corpus  │   │  Query   │
│ Manager │   │  Agent   │
│ (Admin) │   │(Everyone)│
└─────────┘   └──────────┘
```

### Components

- **Orchestrator** - Routes requests to appropriate sub-agent
- **Corpus Manager** - Handles admin operations (create/delete/list)
- **Query Agent** - Handles document queries (all users)

### Files

```
master_rag_agent/
├── config.py                  # ⚙️ MAIN CONFIG - Edit this!
├── env.example                # Environment variables template
│
├── agent.py                   # Root agent export
├── orchestrator_agent.py      # Main orchestrator
├── auth.py                    # Authorization system
│
├── sub_agents/
│   ├── corpus_manager_agent.py
│   └── query_agent.py
│
├── tools/                     # All operations
│   ├── create_corpus.py
│   ├── delete_corpus.py
│   ├── list_corpora.py
│   ├── add_data.py
│   ├── delete_document.py
│   └── rag_query.py
│
├── server.py                  # Flask API for Cloud Run
├── Dockerfile                 # Container configuration
├── deploy.sh                  # Deployment script
└── Makefile                   # Convenience commands
```

## 🔐 Role-Based Access Control

### Admin Role
- ✅ Create/delete corpora
- ✅ Add/delete documents
- ✅ List all corpora
- ✅ Query documents

### User Role
- ✅ Query documents
- ❌ Cannot manage corpora/documents

### Custom Roles
Add your own roles in `config.py`! See customization section above.

## 🧪 Local Testing

```bash
# Test as admin
make test-admin

# Test as user
make test-user

# Test authorization
./test_authorization.sh

# Debug mode
make debug
```

## 📦 API Usage (Cloud Run)

### 1. Create Session

```bash
curl -X POST https://your-service.run.app/session \
  -H 'Content-Type: application/json' \
  -d '{"user_id": "admin1", "user_role": "admin"}'
```

### 2. Query

```bash
TOKEN="your-session-token"

curl -X POST https://your-service.run.app/query \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"query": "List all corpora"}'
```

### 3. Logout

```bash
curl -X DELETE https://your-service.run.app/session \
  -H "Authorization: Bearer $TOKEN"
```

## 🎯 Use Cases

### Multi-Department Organization
```bash
# Finance
uvx agent-starter-pack create finance_rag -a github.com/mohit-cfc/master_rag_agent
# Edit config.py: Set finance-specific instructions

# HR
uvx agent-starter-pack create hr_rag -a github.com/mohit-cfc/master_rag_agent
# Edit config.py: Set HR-specific instructions

# Legal
uvx agent-starter-pack create legal_rag -a github.com/mohit-cfc/master_rag_agent
# Edit config.py: Set legal-specific instructions
```

### Dev/Staging/Prod Environments
```bash
# Dev
uvx agent-starter-pack create rag_dev -a github.com/mohit-cfc/master_rag_agent@v1.0.0

# Staging
uvx agent-starter-pack create rag_staging -a github.com/mohit-cfc/master_rag_agent@v1.0.0

# Production
uvx agent-starter-pack create rag_prod -a github.com/mohit-cfc/master_rag_agent@v1.1.0
```

## 🔄 Updating

When the template gets updated:

```bash
# Create new instance with latest version
uvx agent-starter-pack create my_rag_v2 \
  -a github.com/mohit-cfc/master_rag_agent@v1.1.0

# Copy your config
cp ../my_rag_v1/config.py config.py
cp ../my_rag_v1/.env .env

# Redeploy
make deploy
```

## 🛠️ Make Commands

```bash
make install        # Install dependencies
make playground     # Launch ADK web playground
make test-admin     # Test as admin
make test-user      # Test as user
make deploy         # Deploy to Cloud Run
make format         # Format code
make lint           # Lint code
make clean          # Clean generated files
make help           # Show all commands
```

## 📝 Environment Variables

See `env.example` for all available configuration options.

**Required:**
- `GOOGLE_CLOUD_PROJECT`
- `GOOGLE_CLOUD_LOCATION`

**Optional:**
- `QUERY_CORPUS_NAME` - Default corpus for queries
- `SESSION_EXPIRY_HOURS` - Session duration (default: 24)
- `DAILY_QUERY_LIMIT` - Rate limit (default: 100)

## 🤝 Contributing

This template is designed to be easily customizable:

1. Fork this repository
2. Modify `config.py` for your use case
3. Test locally with `make playground`
4. Deploy with `make deploy`
5. Share your improvements!

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/mohit-cfc/master_rag_agent/issues)
- **Documentation**: See `Documentation/` folder
- **Google ADK**: [Official Docs](https://github.com/google/genai-adk)
- **Agent Starter Pack**: [Official Guide](https://googlecloudplatform.github.io/agent-starter-pack/)

## 📄 License

Apache 2.0 - See LICENSE file

## ✨ What Makes This Template Special

1. **⚙️ Centralized Config** - All customization in `config.py`
2. **🔐 Built-in Authorization** - Production-ready RBAC
3. **🎯 Multi-Agent** - Specialized agents for different tasks
4. **🚀 Deploy-Ready** - One command to Cloud Run
5. **📦 Template-Based** - Easy duplication for teams
6. **🧪 Test-Ready** - Local testing with different roles

---

**Created with ❤️ using Google ADK and Agent Starter Pack**

*One template, infinite RAG agents!* 🚀
