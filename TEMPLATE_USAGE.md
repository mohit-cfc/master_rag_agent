# 📘 Template Usage Guide - Master RAG Agent

This guide shows you how to use the Master RAG Agent as a **remote template** to quickly create and deploy your own RAG agent instances.

## 🎯 What is This Template?

This template allows you to create **multiple independent RAG agent deployments** from a single source, each configured for different:
- Teams (Finance, HR, Legal, etc.)
- Projects (different GCP projects)
- Corpora (different document sets)
- Regions (different geographic locations)

## 🚀 Quick Start

### Step 1: Create Your Agent Instance

```bash
# Create a new agent from this template
uvx agent-starter-pack create my-rag-agent \
  -a github.com/YOUR_USERNAME/master-rag-agent-template

# Navigate to your new agent
cd my-rag-agent
```

### Step 2: Configure Your Instance

```bash
# Copy the environment template
cp env.example .env

# Edit .env with your settings
nano .env
```

**Minimum required configuration:**
```bash
GOOGLE_CLOUD_PROJECT="your-project-id"
GOOGLE_CLOUD_LOCATION="asia-south1"  # Where your corpora are
```

### Step 3: Deploy to Cloud Run

```bash
# Set environment variables for deployment
export GOOGLE_CLOUD_PROJECT="your-project-id"
export GOOGLE_CLOUD_LOCATION="asia-south1"

# Run the deployment script
./deploy.sh
```

That's it! Your RAG agent is now live! 🎉

---

## 📚 Use Case Examples

### Example 1: Finance Department RAG

```bash
# Create instance
uvx agent-starter-pack create finance-rag \
  -a github.com/YOUR_USERNAME/master-rag-agent-template

cd finance-rag

# Configure
cat > .env << EOF
GOOGLE_CLOUD_PROJECT="finance-gcp-project"
GOOGLE_CLOUD_LOCATION="us-central1"
DEFAULT_CORPUS="finance_policies"
SESSION_EXPIRY_HOURS=8
EOF

# Deploy
export GOOGLE_CLOUD_PROJECT="finance-gcp-project"
export GOOGLE_CLOUD_LOCATION="us-central1"
./deploy.sh
```

### Example 2: HR Department RAG

```bash
# Create instance
uvx agent-starter-pack create hr-rag \
  -a github.com/YOUR_USERNAME/master-rag-agent-template

cd hr-rag

# Configure for HR corpus
cat > .env << EOF
GOOGLE_CLOUD_PROJECT="hr-gcp-project"
GOOGLE_CLOUD_LOCATION="europe-west1"
DEFAULT_CORPUS="employee_handbook"
SESSION_EXPIRY_HOURS=24
EOF

# Deploy
export GOOGLE_CLOUD_PROJECT="hr-gcp-project"
export GOOGLE_CLOUD_LOCATION="europe-west1"
./deploy.sh
```

### Example 3: Multiple Teams, Same Project

```bash
# Marketing team
uvx agent-starter-pack create marketing-rag \
  -a github.com/YOUR_USERNAME/master-rag-agent-template

cd marketing-rag
# Edit .env: GOOGLE_CLOUD_PROJECT="company-shared"
# Deploy with service name: marketing-rag-agent

# Sales team
uvx agent-starter-pack create sales-rag \
  -a github.com/YOUR_USERNAME/master-rag-agent-template

cd sales-rag
# Edit .env: GOOGLE_CLOUD_PROJECT="company-shared"
# Deploy with service name: sales-rag-agent
```

---

## ⚙️ Configuration Options

### Essential Configuration

| Variable | Description | Example |
|----------|-------------|---------|
| `GOOGLE_CLOUD_PROJECT` | Your GCP project ID | `my-project-123` |
| `GOOGLE_CLOUD_LOCATION` | Region where corpora are | `asia-south1` |

### Optional Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `DEFAULT_EMBEDDING_MODEL` | Embedding model for RAG | `text-embedding-004` |
| `SESSION_EXPIRY_HOURS` | Session validity duration | `24` |
| `DAILY_QUERY_LIMIT` | Max queries per user/day | `100` |
| `PORT` | Server port | `8080` |

### Local Testing Configuration

| Variable | Description | Values |
|----------|-------------|--------|
| `USER_ROLE` | Role for local testing | `admin` or `user` |
| `USER_ID` | User ID for testing | Any string |
| `USER_EMAIL` | User email for testing | Any email |

---

## 🧪 Testing Your Instance

### Local Testing with ADK Web

```bash
# Test as admin
export USER_ROLE=admin
adk web . --port 8000

# Test as user
export USER_ROLE=user
adk web . --port 8001
```

### Local Testing with Flask Server

```bash
# Start server
python -m master_rag_agent.server

# Create session
curl -X POST http://localhost:8080/session \
  -H 'Content-Type: application/json' \
  -d '{"user_id": "test", "user_role": "admin"}'

# Query
curl -X POST http://localhost:8080/query \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer YOUR_TOKEN' \
  -d '{"query": "List all corpora"}'
```

### Authorization Testing

Use the included test script:

```bash
./test_authorization.sh

# Choose option:
# 1. Test as USER (query-only)
# 2. Test as ADMIN (full access)
# 3. Run both simultaneously
```

---

## 📦 Deployment Workflow

### Standard Workflow

```bash
# 1. Create from template
uvx agent-starter-pack create my-instance \
  -a github.com/YOU/master-rag-agent-template

# 2. Configure
cd my-instance
cp env.example .env
nano .env

# 3. Test locally (optional)
export USER_ROLE=admin
adk web . --port 8000

# 4. Deploy to Cloud Run
export GOOGLE_CLOUD_PROJECT="your-project"
export GOOGLE_CLOUD_LOCATION="your-region"
./deploy.sh

# 5. Test deployment
SERVICE_URL=$(gcloud run services describe master-rag-agent \
  --region your-region \
  --format 'value(status.url)')

curl $SERVICE_URL/health
```

---

## 🔐 Authentication & Authorization

### Creating Sessions

**Admin Session** (full access):
```bash
curl -X POST $SERVICE_URL/session \
  -H 'Content-Type: application/json' \
  -d '{
    "user_id": "admin@company.com",
    "user_role": "admin",
    "user_email": "admin@company.com"
  }'
```

**User Session** (query-only):
```bash
curl -X POST $SERVICE_URL/session \
  -H 'Content-Type: application/json' \
  -d '{
    "user_id": "user@company.com",
    "user_role": "user",
    "user_email": "user@company.com"
  }'
```

### Role Capabilities

| Action | Admin | User |
|--------|-------|------|
| Create corpus | ✅ | ❌ |
| Delete corpus | ✅ | ❌ |
| List corpora | ✅ | ❌ |
| Add documents | ✅ | ❌ |
| Delete documents | ✅ | ❌ |
| Query documents | ✅ | ✅ |

---

## 🎨 Customization Ideas

### Custom Tool Additions

Add your own tools by creating new files in `tools/` and registering them with the appropriate sub-agent.

### Modified Authorization Rules

Edit `auth.py` to change permission mappings:

```python
ROLE_PERMISSIONS = {
    'power_user': {  # Add a new role
        'corpus.create': True,
        'corpus.list': True,
        'document.query': True,
        # ...
    }
}
```

### Different Sub-Agents

Modify or add sub-agents in `sub_agents/` for specialized functionality.

---

## 🐛 Troubleshooting

### Template Creation Fails

```bash
# Ensure you have uv installed
pip install uv

# Try with local path first
uvx agent-starter-pack create test \
  -a local@/path/to/master-rag-agent
```

### Deployment Issues

See [DEPLOYMENT.md](DEPLOYMENT.md) for comprehensive troubleshooting.

Common issues:
- **503 errors**: Check logs with `gcloud run services logs read`
- **Module errors**: Ensure `Deprecated>=1.2.14` in requirements
- **Generic responses**: Ensure multi-agent event collection fix is applied

### Authorization Not Working

1. Verify ADK session state includes `user_role`
2. Check `tool_context` is passed to tools
3. Review logs for permission denied messages

---

## 📊 Multi-Instance Management

### Managing Multiple Deployments

Each instance is independent:

```bash
# List all your Cloud Run services
gcloud run services list --region=your-region

# Monitor specific instance
gcloud run services logs tail my-instance-name --region=your-region

# Update specific instance
cd my-instance-directory
./deploy.sh
```

### Best Practices

1. **Use consistent naming**: `{team}-rag-agent`
2. **Separate projects for isolation**: Different GCP projects per team
3. **Document instance purpose**: Keep README in each instance directory
4. **Tag deployments**: Use labels in Cloud Run for organization

---

## 🌟 Advanced Topics

### Production Upgrades

For production deployments, consider:

1. **Redis for sessions**: Replace in-memory sessions
2. **Cloud SQL**: For persistent data
3. **IAM authentication**: Instead of `--allow-unauthenticated`
4. **Custom domains**: Map to your domain
5. **Monitoring**: Cloud Monitoring + Logging

### CI/CD Integration

Set up automated deployments:

```yaml
# .github/workflows/deploy.yml
name: Deploy RAG Agent
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - run: ./deploy.sh
    env:
      GOOGLE_CLOUD_PROJECT: ${{ secrets.GCP_PROJECT }}
```

---

## 📞 Getting Help

- **Template Issues**: See [DEPLOYMENT.md](DEPLOYMENT.md)
- **Authorization Questions**: See [AUTHORIZATION.md](AUTHORIZATION.md)
- **ADK Questions**: [Google ADK Docs](https://github.com/google/genai-adk)
- **Agent Starter Pack**: [Official Guide](https://googlecloudplatform.github.io/agent-starter-pack/)

---

## 🎓 Next Steps

1. **Test locally** with `adk web`
2. **Deploy to Cloud Run** with `./deploy.sh`
3. **Create multiple instances** for different teams
4. **Share your template** - help others build RAG agents!

---

**Happy RAG Building!** 🚀

*From one template, infinite possibilities!*

