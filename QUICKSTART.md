# Quick Start Guide - Master RAG Agent System

Get up and running with the Master RAG Agent System in 5 minutes!

## Prerequisites

- Python 3.8 or higher
- Google Cloud Project with Vertex AI enabled
- Google Cloud credentials configured

## Step 1: Set Up Environment

1. **Navigate to the directory:**
   ```bash
   cd master_rag_agent
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   ```bash
   cp env.example .env
   ```

4. **Edit `.env` with your details:**
   ```bash
   GOOGLE_CLOUD_PROJECT=your-actual-project-id
   GOOGLE_CLOUD_LOCATION=us-central1
   ```

5. **Authenticate with Google Cloud:**
   ```bash
   gcloud auth application-default login
   ```

## Step 2: Test the System

### Option A: Run Example Script

```bash
python example_usage.py
```

This will demonstrate:
- Listing corpora
- Creating a corpus
- Adding data
- Querying information
- Deleting documents and corpora

### Option B: Interactive Mode

```bash
python example_usage.py --interactive
```

Then try these commands:

```
You: List all corpora
You: Create a new corpus called test_corpus
You: Add this file to test_corpus: https://drive.google.com/file/d/YOUR_FILE_ID/view
You: What does the document say about [topic]?
You: Delete the corpus test_corpus
```

## Step 3: Use in Your Code

```python
from master_rag_agent import orchestrator_agent

# The orchestrator automatically routes to the right sub-agent!

# Corpus management operations
response = orchestrator_agent.run("List all available corpora")
response = orchestrator_agent.run("Create a corpus called 'my_docs'")

# Add documents
response = orchestrator_agent.run(
    "Add this to my_docs: https://drive.google.com/file/d/abc123/view"
)

# Query information
response = orchestrator_agent.run(
    "What information is in my_docs about project timelines?"
)

print(response)
```

## Understanding the System

### The Three Agents

1. **Orchestrator Agent** (Entry Point)
   - You always talk to this agent first
   - It automatically routes your request to the right specialist

2. **Corpus Manager Agent** (Management)
   - Handles: create, delete, list, add data, remove documents
   - Use for: Setting up and organizing your corpora

3. **Query Agent** (Information Retrieval)
   - Handles: searching and retrieving information
   - Use for: Asking questions about your documents

### Example Conversations

**Managing Corpora:**
```
You: Create a corpus for company policies
→ Routes to Corpus Manager Agent

You: List all my corpora
→ Routes to Corpus Manager Agent

You: Add my HR handbook to the policies corpus
→ Routes to Corpus Manager Agent
```

**Querying Information:**
```
You: What does the policy say about vacation days?
→ Routes to Query Agent

You: Find information about remote work guidelines
→ Routes to Query Agent

You: Search for expense reimbursement procedures
→ Routes to Query Agent
```

## Common Use Cases

### Use Case 1: Company Knowledge Base

```python
from master_rag_agent import orchestrator_agent

# Setup
orchestrator_agent.run("Create a corpus called company_kb")
orchestrator_agent.run("Add https://drive.google.com/file/d/.../employee_handbook to company_kb")
orchestrator_agent.run("Add https://drive.google.com/file/d/.../policies to company_kb")

# Query
response = orchestrator_agent.run("What is the PTO policy?")
print(response)
```

### Use Case 2: Research Papers Repository

```python
from master_rag_agent import orchestrator_agent

# Setup
orchestrator_agent.run("Create a corpus called research_papers")
orchestrator_agent.run("Add gs://my-bucket/papers/ to research_papers")

# Query
response = orchestrator_agent.run("What papers discuss machine learning optimization?")
print(response)
```

### Use Case 3: Project Documentation

```python
from master_rag_agent import orchestrator_agent

# Setup
orchestrator_agent.run("Create a corpus called project_docs")
orchestrator_agent.run("Add multiple Google Docs to project_docs")

# Query
response = orchestrator_agent.run("What are the project milestones?")
print(response)
```

## Configuration Options

### Default Query Corpus

If you frequently query the same corpus, set it as default in `.env`:

```bash
QUERY_CORPUS_NAME=my_main_corpus
```

Then you can query without specifying the corpus:

```python
response = orchestrator_agent.run("What is the deadline?")
# Automatically queries my_main_corpus
```

### RAG Parameters

Modify in `config.py`:

```python
DEFAULT_CHUNK_SIZE = 512          # Size of document chunks
DEFAULT_CHUNK_OVERLAP = 100       # Overlap between chunks
DEFAULT_TOP_K = 3                 # Number of results to retrieve
DEFAULT_DISTANCE_THRESHOLD = 0.5  # Similarity threshold (0-1)
```

## Supported File Sources

### Google Drive Files
```
✅ https://drive.google.com/file/d/{FILE_ID}/view
✅ https://docs.google.com/document/d/{FILE_ID}/edit
✅ https://docs.google.com/spreadsheets/d/{FILE_ID}/edit
✅ https://docs.google.com/presentation/d/{FILE_ID}/edit
```

### Google Cloud Storage
```
✅ gs://bucket-name/file.pdf
✅ gs://bucket-name/directory/
```

## Troubleshooting

### "Missing Vertex AI configuration"

Make sure your `.env` file exists and has the correct values:
```bash
cat .env
```

### "Corpus does not exist"

List your corpora first:
```python
orchestrator_agent.run("List all corpora")
```

### "Permission denied"

Ensure you're authenticated:
```bash
gcloud auth application-default login
```

### Import errors

Reinstall dependencies:
```bash
pip install -r requirements.txt --force-reinstall
```

## Next Steps

1. **Read the full README.md** for detailed documentation
2. **Explore the example_usage.py** script to see more patterns
3. **Customize the agents** in `sub_agents/` to fit your needs
4. **Add custom tools** in `tools/` directory

## Getting Help

- Check the main [README.md](README.md) for detailed documentation
- Review example code in [example_usage.py](example_usage.py)
- Refer to [Google ADK Samples](https://github.com/google/adk-samples/tree/main/python/agents)

## Quick Reference

```python
from master_rag_agent import orchestrator_agent

# Corpus Management
orchestrator_agent.run("Create corpus X")
orchestrator_agent.run("Delete corpus X")
orchestrator_agent.run("List all corpora")
orchestrator_agent.run("Add URL to corpus X")
orchestrator_agent.run("Delete document Y from corpus X")

# Querying
orchestrator_agent.run("What is [question]?")
orchestrator_agent.run("Search for [topic]")
orchestrator_agent.run("Find information about [subject]")
```

Happy querying! 🚀

