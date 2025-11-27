# Master RAG Agent System

A hierarchical agent system built with Google's ADK (Agent Development Kit) for managing and querying Vertex AI RAG (Retrieval-Augmented Generation) corpora.

## Overview

The Master RAG Agent System consists of:

1. **Orchestrator Agent**: The main entry point that intelligently routes user requests to specialized sub-agents
2. **Corpus Manager Agent**: Handles all corpus CRUD operations and document management
3. **Query Agent**: Specializes in querying documents within corpora to retrieve relevant information

```
┌─────────────────────────────────────┐
│   Orchestrator Agent                │
│   (Routes requests)                 │
└───────────┬─────────────────────────┘
            │
            ├──────────────┬─────────────────┐
            ▼              ▼                 ▼
    ┌───────────────┐  ┌──────────────┐  
    │ Corpus        │  │ Query        │  
    │ Manager       │  │ Agent        │  
    │ Agent         │  │              │  
    └───────────────┘  └──────────────┘  
         │                   │
         │                   │
         ▼                   ▼
    [Corpus CRUD]       [Document Query]
    [Document Mgmt]     [Info Retrieval]
```

## Features

### Corpus Manager Agent

- **Create Corpus**: Create new RAG corpora for organizing documents
- **Delete Corpus**: Remove entire corpora (with confirmation)
- **List Corpora**: View all available corpora with metadata
- **Add Data**: Import documents from Google Drive or GCS
- **Delete Document**: Remove specific documents from a corpus

### Query Agent

- **Query Documents**: Ask natural language questions and retrieve relevant information
- **Source Citations**: Get references to source documents
- **Relevance Scoring**: Understand how relevant results are
- **Configurable**: Can be configured to use a specific corpus by default

## Installation

1. Clone this repository or navigate to the `master_rag_agent` directory

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Set up your environment variables:

```bash
cp .env.example .env
```

4. Edit `.env` with your Google Cloud credentials:

```bash
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1

# Optional: Configure default corpus for Query Agent
QUERY_CORPUS_NAME=my-default-corpus
QUERY_DOCUMENT_NAME=
```

## Usage

### Python API

```python
from master_rag_agent import orchestrator_agent

# The orchestrator automatically routes to the appropriate sub-agent

# Management operations (→ Corpus Manager Agent)
response = orchestrator_agent.run("List all available corpora")
response = orchestrator_agent.run("Create a new corpus called 'policies'")
response = orchestrator_agent.run("Add this file to the corpus: https://drive.google.com/file/d/...")

# Query operations (→ Query Agent)
response = orchestrator_agent.run("What is the vacation policy?")
response = orchestrator_agent.run("Search for information about benefits")

print(response)
```

### Interactive Mode

Run the example script in interactive mode:

```bash
python example_usage.py --interactive
```

This allows you to have a natural conversation with the orchestrator:

```
You: Create a corpus for company policies
Agent: [Creates corpus via Corpus Manager Agent]

You: Add my policy document to it
Agent: [Adds document via Corpus Manager Agent]

You: What does it say about vacation days?
Agent: [Queries via Query Agent]
```

### Example Script

Run the provided example:

```bash
python example_usage.py
```

## Architecture

### Directory Structure

```
master_rag_agent/
├── __init__.py                 # Package initialization and Vertex AI setup
├── config.py                   # Configuration and environment variables
├── orchestrator_agent.py       # Main orchestrator agent
├── sub_agents/
│   ├── __init__.py
│   ├── corpus_manager_agent.py # Corpus management sub-agent
│   └── query_agent.py          # Document querying sub-agent
├── tools/
│   ├── __init__.py
│   ├── utils.py                # Utility functions
│   ├── create_corpus.py        # Tool: Create corpus
│   ├── delete_corpus.py        # Tool: Delete corpus
│   ├── list_corpora.py         # Tool: List corpora
│   ├── add_data.py             # Tool: Add documents
│   ├── delete_document.py      # Tool: Delete document
│   └── rag_query.py            # Tool: Query documents
├── example_usage.py            # Example usage scripts
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variable template
└── README.md                   # This file
```

### Agent Hierarchy

1. **Orchestrator Agent** (`orchestrator_agent.py`)
   - Analyzes user intent
   - Routes to appropriate sub-agent
   - Coordinates multi-step operations
   - No direct tool access (delegates everything)

2. **Corpus Manager Agent** (`sub_agents/corpus_manager_agent.py`)
   - Specialized in corpus and document management
   - Has access to management tools
   - Handles all CRUD operations

3. **Query Agent** (`sub_agents/query_agent.py`)
   - Specialized in information retrieval
   - Has access to query tools
   - Synthesizes answers from retrieved information

## Configuration Options

### Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `GOOGLE_CLOUD_PROJECT` | Your GCP project ID | Yes | - |
| `GOOGLE_CLOUD_LOCATION` | GCP region (e.g., us-central1) | Yes | - |
| `QUERY_CORPUS_NAME` | Default corpus for Query Agent | No | "" |
| `QUERY_DOCUMENT_NAME` | Context about documents | No | "" |

### RAG Settings (in `config.py`)

```python
DEFAULT_CHUNK_SIZE = 512              # Document chunk size
DEFAULT_CHUNK_OVERLAP = 100           # Overlap between chunks
DEFAULT_TOP_K = 3                     # Number of results to retrieve
DEFAULT_DISTANCE_THRESHOLD = 0.5      # Similarity threshold
```

## Example Workflows

### Workflow 1: Creating and Populating a Corpus

```python
from master_rag_agent import orchestrator_agent

# Step 1: Create corpus
orchestrator_agent.run("Create a corpus called 'company_docs'")

# Step 2: Add documents
orchestrator_agent.run(
    "Add these documents to company_docs: "
    "https://drive.google.com/file/d/abc123/view, "
    "https://drive.google.com/file/d/def456/view"
)

# Step 3: Verify
orchestrator_agent.run("List all corpora")
```

### Workflow 2: Querying Information

```python
from master_rag_agent import orchestrator_agent

# Query specific corpus
response = orchestrator_agent.run(
    "Search company_docs for information about the expense policy"
)

# Follow-up query
response = orchestrator_agent.run(
    "What is the maximum amount for meal expenses?"
)
```

### Workflow 3: Corpus Maintenance

```python
from master_rag_agent import orchestrator_agent

# List all corpora
orchestrator_agent.run("Show me all available corpora")

# Delete a specific document
orchestrator_agent.run(
    "Delete document 'doc_123' from company_docs"
)

# Delete entire corpus
orchestrator_agent.run(
    "Delete the corpus old_policies"
)
```

## How the Orchestrator Works

The orchestrator uses natural language understanding to route requests:

### Routing Logic

**To Corpus Manager Agent:**
- Keywords: create, delete, list, add, remove, upload, import
- Phrases: "new corpus", "delete corpus", "show corpora", "add document"

**To Query Agent:**
- Keywords: what, where, when, how, find, search, tell, explain
- Phrases: "information about", "look for", "search for", "tell me about"

### Multi-Agent Coordination

Some requests may require multiple agents:

1. **Sequential Operations**: 
   ```
   User: "Create a corpus and add my file to it"
   → Corpus Manager: Create corpus
   → Corpus Manager: Add file
   ```

2. **Prerequisites**:
   ```
   User: "Query the new_corpus"
   → Orchestrator checks if corpus exists
   → If not: Guide user to create it first
   → If yes: Route to Query Agent
   ```

## Supported Data Sources

### Google Drive
```
https://drive.google.com/file/d/{FILE_ID}/view
https://docs.google.com/document/d/{FILE_ID}/edit
https://docs.google.com/spreadsheets/d/{FILE_ID}/edit
https://docs.google.com/presentation/d/{FILE_ID}/edit
```

### Google Cloud Storage
```
gs://bucket-name/path/to/file
gs://bucket-name/directory/
```

## Error Handling

The system provides clear error messages and suggestions:

```python
# Corpus doesn't exist
response = orchestrator_agent.run("Query non_existent_corpus")
# → "Corpus 'non_existent_corpus' does not exist. Please create it first..."

# Invalid data path
response = orchestrator_agent.run("Add invalid_url to my_corpus")
# → "Invalid paths: Please provide Google Drive URLs or GCS paths"

# Missing confirmation for deletion
response = orchestrator_agent.run("Delete my_corpus")
# → "Deletion requires explicit confirmation..."
```

## Troubleshooting

### Issue: "Missing Vertex AI configuration"

**Solution**: Ensure your `.env` file has the correct values:
```bash
GOOGLE_CLOUD_PROJECT=your-actual-project-id
GOOGLE_CLOUD_LOCATION=us-central1
```

### Issue: "Corpus does not exist"

**Solution**: List available corpora first:
```python
orchestrator_agent.run("List all corpora")
```

### Issue: Authentication errors

**Solution**: Ensure you're authenticated with Google Cloud:
```bash
gcloud auth application-default login
```

## Advanced Usage

### Direct Sub-Agent Access

You can bypass the orchestrator and call sub-agents directly:

```python
from master_rag_agent.sub_agents.corpus_manager_agent import corpus_manager_agent
from master_rag_agent.sub_agents.query_agent import query_agent

# Direct corpus management
corpus_manager_agent.run("Create corpus called 'test'")

# Direct querying
query_agent.run("Search for project deadlines")
```

### Custom Tool Configuration

You can modify the tools' behavior by adjusting settings in `config.py`:

```python
# Increase number of results
DEFAULT_TOP_K = 5

# Adjust similarity threshold
DEFAULT_DISTANCE_THRESHOLD = 0.3

# Change chunk size
DEFAULT_CHUNK_SIZE = 1024
```

## API Reference

### Orchestrator Agent

```python
orchestrator_agent.run(prompt: str) -> str
```

Main entry point for all operations. Automatically routes to sub-agents.

### Corpus Manager Agent

**Tools:**
- `create_corpus(corpus_name: str)` → dict
- `delete_corpus(corpus_name: str, confirm: bool)` → dict
- `list_corpora()` → dict
- `add_data(corpus_name: str, paths: List[str])` → dict
- `delete_document(corpus_name: str, document_id: str)` → dict

### Query Agent

**Tools:**
- `rag_query(corpus_name: str, query: str)` → dict

## References

- [Google ADK Samples](https://github.com/google/adk-samples/tree/main/python/agents)
- [Vertex AI RAG Documentation](https://cloud.google.com/vertex-ai/docs/generative-ai/model-reference/rag-api)
- [Google Agent Development Kit](https://github.com/google/adk)

## License

This project follows the same license as the parent repository.

## Contributing

Contributions are welcome! Please ensure:
- Code follows existing patterns
- New tools are properly registered with appropriate agents
- Documentation is updated
- Examples are provided for new features

