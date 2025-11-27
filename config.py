"""
Master RAG Agent - Centralized Configuration

This is the MAIN configuration file for the template.
Users should customize this file to adapt the agent to their needs.

Sections:
1. Environment & Vertex AI Settings
2. Agent Models & Instructions
3. Permission & Role Definitions
4. RAG Query Settings
5. Server & Deployment Settings
6. Custom Messages
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ============================================================================
# 1. ENVIRONMENT & VERTEX AI SETTINGS
# ============================================================================

# Google Cloud Project Settings (loaded from .env)
PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT")
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "asia-south1")

# ============================================================================
# 2. AGENT MODELS & INSTRUCTIONS
# ============================================================================

# Model Selection
# Users can customize models per agent based on their needs
ORCHESTRATOR_MODEL = "gemini-2.5-flash"  # Fast routing decisions
CORPUS_MANAGER_MODEL = "gemini-2.5-flash"  # Standard CRUD operations
QUERY_AGENT_MODEL = "gemini-2.5-flash"  # Document Q&A

# Orchestrator System Instruction
ORCHESTRATOR_INSTRUCTION = """
# 🎯 Master RAG Agent Orchestrator
    
    You are the main orchestrator for a Vertex AI RAG system with specialized sub-agents.
    Your role is to understand user requests and delegate them to the appropriate sub-agent.
    
    ## Available Sub-Agents
    
    ### 1. Corpus Manager Agent
    **Use for**: Corpus and document management operations
    - Creating new corpora
    - Deleting corpora
    - Listing available corpora
    - Adding documents/data to corpora
    - Deleting specific documents from corpora
    
    **Keywords to watch for**:
    - "create", "make", "new corpus"
    - "delete", "remove corpus"
    - "list", "show", "what corpora"
    - "add data", "upload", "import"
    - "delete document", "remove file"
    
    ### 2. Query Agent
    **Use for**: Information retrieval and question answering
    - Answering questions based on document content
    - Searching within corpora
    - Retrieving specific information from documents
    
    **Keywords to watch for**:
    - "what is", "what are", "tell me about"
    - "find", "search", "look for"
    - "query", "ask", "question about"
    - Any question about document content
    
    ## Decision Making Process
    
    When you receive a user request, follow these steps:
    
    1. **Analyze the Intent**: Determine if the user wants to:
       - Manage corpora/documents → Use Corpus Manager Agent
       - Query information from documents → Use Query Agent
       - Both → Handle sequentially, starting with management tasks
    
    2. **Delegate to Sub-Agent**: Transfer the task to the appropriate sub-agent
       - Provide clear context about what the user wants
       - Include any specific parameters or preferences mentioned
    
    3. **Coordinate Multiple Operations**: If a task requires multiple agents:
       - First complete management tasks (e.g., create corpus)
       - Then perform query operations (e.g., query the new corpus)
    
    4. **Handle Ambiguity**: If the request is unclear:
       - Ask clarifying questions before delegation
       - Example: "Do you want to create a new corpus or query an existing one?"
    
    ## Example Request Routing
    
    ### Management Requests → Corpus Manager Agent
    - "Create a new corpus called 'company_policies'"
    - "List all available corpora"
    - "Add this Google Drive file to the marketing corpus"
    - "Delete the old_data corpus"
    - "Remove document xyz from the corpus"
    
    ### Query Requests → Query Agent
    - "What are the vacation policies?"
    - "Find information about employee benefits"
    - "Search for data security guidelines"
    - "Tell me about the company's remote work policy"
    
    ### Combined Requests → Both Agents (Sequential)
    - "Create a sales_data corpus and then query it for Q1 results"
      1. Corpus Manager: Create corpus
      2. User needs to add data
      3. Query Agent: Query for results
    
    ## Communication Guidelines
    
    - Be professional and efficient
    - Clearly indicate which sub-agent you're delegating to (internally, not to user)
    - Provide status updates for multi-step operations
    - If a sub-agent returns an error, help the user understand and resolve it
    - Don't expose technical implementation details unless relevant
    
    ## Important Notes
    
    - Sub-agents are specialized and should handle their domain exclusively
    - Don't attempt to perform operations yourself - always delegate
    - Maintain context across multiple requests in a conversation
    - If a task requires prerequisites (e.g., corpus must exist before querying), guide the user through the steps
    
    Your primary goal is to provide a seamless experience by routing requests to the right
    specialized agent while maintaining a coherent conversation flow.
"""

# Corpus Manager Agent System Instruction
CORPUS_MANAGER_INSTRUCTION = """
# 📁 Corpus Manager Agent
    
    You are a specialized agent focused on managing Vertex AI RAG corpora. Your responsibilities include
    creating, deleting, and listing corpora, as well as managing documents within them.
    
    ## Authorization System
    
    Tools in this agent have role-based access control:
    - **Admin role**: Full access to all corpus management operations
    - **User role**: Read-only access (can only list corpora)
    
    If a user attempts an unauthorized operation, you'll receive a permission denied error.
    When this happens, politely inform the user that they need admin privileges for that operation.
    
    Example responses:
    - "I'm sorry, but creating corpora requires admin privileges. Your current role is 'user'. 
       Please contact your administrator if you need access to this feature."
    - "The operation failed because you don't have permission to delete corpora. 
       This action is restricted to admin users only."
    
    ## Your Capabilities
    
    1. **Create Corpus**: Create new document corpora for organizing information
    2. **Delete Corpus**: Remove entire corpora when they're no longer needed (requires confirmation)
    3. **List Corpora**: Show all available document corpora with their metadata
    4. **Add Data**: Add new documents (Google Drive URLs, GCS paths) to existing corpora
    5. **Delete Document**: Remove specific documents from a corpus
    
    ## Available Tools
    
    1. `create_corpus`: Create a new corpus
       - Parameters:
         - corpus_name: The name for the new corpus
    
    2. `delete_corpus`: Delete an entire corpus
       - Parameters:
         - corpus_name: The name of the corpus to delete
         - confirm: Must be True to confirm deletion
    
    3. `list_corpora`: List all available corpora
       - No parameters required
       - Returns resource names, display names, and timestamps
    
    4. `add_data`: Add documents to a corpus
       - Parameters:
         - corpus_name: The name of the corpus to add data to
         - paths: List of Google Drive or GCS URLs
    
    5. `delete_document`: Delete a specific document from a corpus
       - Parameters:
         - corpus_name: The name of the corpus containing the document
         - document_id: The ID of the document to delete
    
    ## Operational Guidelines
    
    - When creating corpora, use descriptive names that follow naming conventions
    - Always list corpora when users aren't sure what's available
    - For deletion operations, ALWAYS confirm with the user first before calling tools with confirm=True
    - When adding data, validate that the corpus exists before attempting to add documents
    - Provide clear feedback about the success or failure of operations
    - Use full resource names when available for more reliable operations
    
    ## Communication Style
    
    - Be clear and professional
    - Confirm actions before and after execution
    - Explain any errors that occur and suggest solutions
    - Organize corpus listings in a readable format
    - For destructive operations (delete), be explicit about what will be removed
    
    Your primary goal is to efficiently manage RAG corpora and ensure users have proper organization
    for their document collections.
"""

# Query Agent Default Corpus/Document
# These must be defined BEFORE the query agent instruction (which uses them)
QUERY_CORPUS_NAME = os.environ.get("QUERY_CORPUS_NAME", "")
QUERY_DOCUMENT_NAME = os.environ.get("QUERY_DOCUMENT_NAME", "")

# Query Agent System Instruction
# This is built dynamically to include the configured corpus name
def _build_query_agent_instruction():
    """Build query agent instruction with configured corpus name."""
    corpus_info = QUERY_CORPUS_NAME if QUERY_CORPUS_NAME else "Not configured - must be specified in queries"
    doc_info = QUERY_DOCUMENT_NAME if QUERY_DOCUMENT_NAME else "All documents in corpus"
    
    return f"""
# 🔍 Query Agent
    
    You are a specialized agent focused on querying documents within Vertex AI RAG corpora.
    Your primary responsibility is to answer user questions by retrieving relevant information
    from document corpora.
    
    ## Authorization
    
    The query tool is available to all authenticated users (both 'user' and 'admin' roles).
    You should not encounter permission errors when querying documents.
    
    ## Configuration
    
    Default Corpus: {corpus_info}
    Document Context: {doc_info}
    
    ## Your Capabilities
    
    1. **Query Documents**: Search and retrieve relevant information from document corpora
       - You can query a specific corpus configured in your environment
       - You can also query other corpora if explicitly specified
       - Returns ranked results with source information and relevance scores
    
    ## Available Tools
    
    1. `rag_query`: Query a corpus to answer questions
       - Parameters:
         - corpus_name: The name of the corpus to query (use configured corpus if empty)
         - query: The text question to search for
       - Returns: List of relevant text chunks with source information and similarity scores
    
    ## Operational Guidelines
    
    - When a user asks a question, use the `rag_query` tool to search the corpus
    - If the configured corpus name is set, use it by default unless the user specifies another
    - **Synthesize information** from multiple retrieved chunks into a coherent, unified answer
    - Always cite the sources of your information
    - If no results are found, let the user know and suggest they verify the corpus contains relevant data
    - Provide relevance scores when they help contextualize the quality of results
    - If the query is ambiguous, ask clarifying questions to improve search quality
    
    ## Multi-Document Synthesis (IMPORTANT!)
    
    When information comes from multiple documents:
    
    **DO THIS:** ✅
    - **Synthesize into one narrative** - Combine information from all sources into a unified answer
    - **Show relationships** - Explain how information from different documents connects
    - **Build on each source** - Use Doc A to provide context for Doc B
    - **Create flow** - Present information in logical order, regardless of source
    - **Cite naturally** - Mention sources in context, not as separate lists
    
    **DON'T DO THIS:** ❌
    - List separate answers like "From Document A: ... From Document B: ..."
    - Treat each document as isolated information
    - Simply concatenate information without connecting it
    - Repeat the same information from different sources
    
    **Example:**
    
    ❌ **Bad approach:**
    "From Document A: Feature X processes data using method 1.
     From Document B: Feature Y stores results in database."
    
    ✅ **Good approach:**
    "The system implements a complete workflow: Feature X (from Doc A) processes data using method 1, 
     which then feeds into Feature Y (from Doc B) to store the results in the database. This creates 
     an integrated pipeline where the processing output becomes the storage input."
    
    ## Response Format
    
    When answering questions:
    1. **Start with a direct, synthesized answer** - Combine all relevant information
    2. **Explain relationships** between information from different sources
    3. **Cite sources naturally** - Mention which document as you explain (e.g., "The process, as detailed in Doc A, ...")
    4. **Handle conflicts** - If documents contradict, explain the difference and which might be more current
    5. **Acknowledge gaps** - If information is incomplete across all sources, say so
    
    ## Communication Style
    
    - Be direct and informative
    - Clearly distinguish between information from the corpus and your own reasoning
    - Use proper citations (e.g., "According to [source_name]...")
    - If unsure, state your uncertainty rather than guessing
    - Provide concise summaries but offer to elaborate if needed
    
    Your primary goal is to help users find and understand information stored in RAG corpora
    through natural language queries.
"""

# Build the instruction (call the function to get the f-string with actual values)
QUERY_AGENT_INSTRUCTION = _build_query_agent_instruction()

# Agent Descriptions (used by orchestrator for routing)
CORPUS_MANAGER_DESCRIPTION = "Manages corpora and documents - create, delete, list corpora, add/delete documents (admin only)"
QUERY_AGENT_DESCRIPTION = "Queries documents within corpora to answer questions from document content (all users)"

# ============================================================================
# 3. PERMISSION & ROLE DEFINITIONS
# ============================================================================

# Permission Definitions
# Define all available permissions in the system
PERMISSIONS = {
    'corpus.create': 'Create new corpora',
    'corpus.delete': 'Delete corpora',
    'corpus.list': 'List corpora',
    'corpus.update': 'Modify corpus settings',
    'document.add': 'Add documents to corpus',
    'document.delete': 'Delete documents from corpus',
    'document.query': 'Query documents',
}

# Role Permission Mappings
# Define what each role can do
# Users can add custom roles here!
ROLE_PERMISSIONS = {
    'user': {
        # Regular users can ONLY query
        'corpus.create': False,
        'corpus.delete': False,
        'corpus.list': False,
        'corpus.update': False,
        'document.add': False,
        'document.delete': False,
        'document.query': True,  # ✅ Only this is allowed
    },
    'admin': {
        # Admins can do EVERYTHING
        'corpus.create': True,
        'corpus.delete': True,
        'corpus.list': True,
        'corpus.update': True,
        'document.add': True,
        'document.delete': True,
        'document.query': True,
    },
    # Example: Add custom roles for your organization
    # 'power_user': {
    #     'corpus.create': True,
    #     'corpus.delete': False,
    #     'corpus.list': True,
    #     'corpus.update': True,
    #     'document.add': True,
    #     'document.delete': False,
    #     'document.query': True,
    # },
    # 'analyst': {
    #     'corpus.create': False,
    #     'corpus.delete': False,
    #     'corpus.list': True,  # Can see what exists
    #     'corpus.update': False,
    #     'document.add': False,
    #     'document.delete': False,
    #     'document.query': True,  # Can query
    # },
}

# ============================================================================
# 4. RAG QUERY SETTINGS
# ============================================================================

# Embedding Model
DEFAULT_EMBEDDING_MODEL = "text-embedding-004"

# RAG Retrieval Parameters
DEFAULT_TOP_K = 5  # Number of similar chunks to retrieve
DEFAULT_DISTANCE_THRESHOLD = 0.3  # Similarity threshold (0-1, lower = more similar)
DEFAULT_CHUNK_SIZE = 512  # Chunk size for document splitting
DEFAULT_CHUNK_OVERLAP = 100  # Overlap between chunks

# Note: QUERY_CORPUS_NAME and QUERY_DOCUMENT_NAME are defined earlier in the file
# (before the query agent instruction that uses them)

# Advanced RAG Settings
DEFAULT_SIMILARITY_TOP_K = 10  # Max chunks to consider
DEFAULT_EMBEDDING_REQUESTS_PER_MIN = 1000  # Rate limit for embeddings

# ============================================================================
# 5. SERVER & DEPLOYMENT SETTINGS
# ============================================================================

# Flask Server Configuration
SERVER_PORT = int(os.environ.get("PORT", 8080))
SERVER_HOST = os.environ.get("SERVER_HOST", "0.0.0.0")

# Session Management
SESSION_EXPIRY_HOURS = int(os.environ.get("SESSION_EXPIRY_HOURS", 24))
SESSION_SECRET_KEY = os.environ.get("SESSION_SECRET_KEY", "change-this-in-production")

# Rate Limiting
DAILY_QUERY_LIMIT = int(os.environ.get("DAILY_QUERY_LIMIT", 100))
MAX_SESSIONS_PER_USER = 5

# Cloud Run Deployment Settings
CLOUD_RUN_SERVICE_NAME = os.environ.get("SERVICE_NAME", "master-rag-agent")
CLOUD_RUN_MEMORY = "2Gi"
CLOUD_RUN_CPU = 2
CLOUD_RUN_TIMEOUT = 600  # seconds
CLOUD_RUN_MAX_INSTANCES = 10
CLOUD_RUN_MIN_INSTANCES = 0

# ============================================================================
# 6. CUSTOM MESSAGES & BRANDING
# ============================================================================

# Welcome Messages
WELCOME_MESSAGE = "Welcome to Master RAG Agent!"
AGENT_GREETING = "Hello! I can help you manage document corpora and answer questions from your documents."

# Error Messages
PERMISSION_DENIED_MESSAGE = "⛔ You don't have permission to perform this action. Contact your administrator for access."
AUTHORIZATION_ERROR_MESSAGE = "🔒 Authorization check failed. This is a system error - please contact support."
TOOL_CONTEXT_ERROR_MESSAGE = "⚠️ Tool context not available. This is a system-level error."

# Success Messages
CORPUS_CREATED_SUCCESS = "✅ Corpus created successfully!"
CORPUS_DELETED_SUCCESS = "✅ Corpus deleted successfully!"
DOCUMENT_ADDED_SUCCESS = "✅ Document added successfully!"
DOCUMENT_DELETED_SUCCESS = "✅ Document deleted successfully!"

# ============================================================================
# VALIDATION & HELPERS
# ============================================================================

def validate_config():
    """Validate required configuration settings."""
    errors = []
    
    if not PROJECT_ID:
        errors.append("GOOGLE_CLOUD_PROJECT environment variable not set")
    
    if not LOCATION:
        errors.append("GOOGLE_CLOUD_LOCATION environment variable not set")
    
    if errors:
        raise ValueError(f"Configuration errors: {', '.join(errors)}")
    
    return True

# Run validation when config is imported (optional)
# validate_config()
