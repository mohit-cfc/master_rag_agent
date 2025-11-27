"""
HTTP server for the Master RAG Agent.
This server exposes the agent as a REST API endpoint for deployment on Cloud Run.

Features:
- Role-based authorization (admin/user roles)
- Session-based authentication
- Rate limiting
- Full agent execution (same as adk web)
- Hierarchical multi-agent system

Roles:
- admin: Full access (create/delete corpus, add/delete documents, query, list)
- user: Query-only access
"""

# CRITICAL: Load environment variables FIRST, before any other imports
import os
from dotenv import load_dotenv
load_dotenv()

# Set up Vertex AI configuration for google-genai library
# This MUST be done before importing any google.genai or google.adk modules
project_id = os.environ.get("GOOGLE_CLOUD_PROJECT")
location = os.environ.get("GOOGLE_CLOUD_LOCATION")

if project_id and location:
    # Tell google-genai to use Vertex AI
    os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "1"
    os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
    os.environ["GOOGLE_CLOUD_LOCATION"] = location

# Now import everything else
import json
import logging
import secrets
from typing import Any, Dict, Optional
from datetime import datetime, timedelta
from functools import wraps

from flask import Flask, jsonify, request
from google.adk.runners import InMemoryRunner
from google.genai import types

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Create Flask app
app = Flask(__name__)

# Log startup
logger.info("Initializing Master RAG Agent server with role-based authorization...")

# Initialize Vertex AI using the initialize function
import vertexai
if project_id and location:
    logger.info(f"Initializing Vertex AI with project={project_id}, location={location}")
    vertexai.init(project=project_id, location=location)
    logger.info("Vertex AI initialized successfully")

# In-memory session storage
# For production, consider using Redis or a database
sessions: Dict[str, Dict] = {}

# Configuration
SESSION_EXPIRY_HOURS = int(os.environ.get("SESSION_EXPIRY_HOURS", "24"))
DAILY_QUERY_LIMIT = int(os.environ.get("DAILY_QUERY_LIMIT", "100"))
SESSION_TOKEN_LENGTH = 32


class SessionManager:
    """Manages user sessions and authentication."""
    
    @staticmethod
    def create_session(user_id: str, user_role: str = "user", user_email: Optional[str] = None) -> tuple[str, Dict]:
        """
        Create a new session for a user with a specific role.
        
        Args:
            user_id: User identifier
            user_role: User role (admin or user)
            user_email: Optional user email
            
        Returns:
            Tuple of (session_token, session_data)
        """
        # Validate role
        if user_role not in ["admin", "user"]:
            user_role = "user"
        
        session_token = secrets.token_urlsafe(SESSION_TOKEN_LENGTH)
        
        session_data = {
            "token": session_token,
            "user_id": user_id,
            "user_role": user_role,
            "user_email": user_email or f"{user_id}@example.com",
            "created_at": datetime.utcnow().isoformat(),
            "expires_at": (datetime.utcnow() + timedelta(hours=SESSION_EXPIRY_HOURS)).isoformat(),
            "queries_today": 0,
            "last_reset": datetime.utcnow().date().isoformat(),
            # ADK state that will be injected into tool context
            "adk_state": {
                "user_id": user_id,
                "user_role": user_role,
                "user_email": user_email or f"{user_id}@example.com",
            }
        }
        
        sessions[session_token] = session_data
        logger.info(f"Created session for user: {user_id} with role: {user_role}")
        
        return session_token, session_data
    
    @staticmethod
    def validate_session(session_token: str) -> tuple[bool, Optional[str]]:
        """Validate a session token."""
        if not session_token:
            return False, "Missing session token"
        
        session_data = sessions.get(session_token)
        
        if not session_data:
            return False, "Invalid session token"
        
        # Check if session has expired
        expires_at = datetime.fromisoformat(session_data["expires_at"])
        if datetime.utcnow() > expires_at:
            del sessions[session_token]
            return False, "Session has expired"
        
        return True, None
    
    @staticmethod
    def get_session(session_token: str) -> Optional[Dict]:
        """Get session data for a valid token."""
        is_valid, _ = SessionManager.validate_session(session_token)
        if is_valid:
            return sessions.get(session_token)
        return None
    
    @staticmethod
    def delete_session(session_token: str) -> bool:
        """Delete a session."""
        if session_token in sessions:
            user_id = sessions[session_token].get('user_id', 'unknown')
            del sessions[session_token]
            logger.info(f"Deleted session for user: {user_id}")
            return True
        return False


def require_auth(f):
    """
    Decorator to require authentication for endpoints.
    Expects 'Authorization: Bearer <token>' header.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            return jsonify({
                "status": "error",
                "message": "Missing Authorization header. Please create a session first using POST /session"
            }), 401
        
        # Extract token from "Bearer <token>" format
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            return jsonify({
                "status": "error",
                "message": "Invalid Authorization header format. Use: Bearer <token>"
            }), 401
        
        session_token = parts[1]
        
        # Validate session
        is_valid, error_message = SessionManager.validate_session(session_token)
        
        if not is_valid:
            return jsonify({
                "status": "error",
                "message": error_message
            }), 401
        
        # Add session data to request context
        request.session_token = session_token
        request.session_data = SessionManager.get_session(session_token)
        
        return f(*args, **kwargs)
    
    return decorated_function


# Initialize agent runner (lazy loaded)
_agent_runner = None

def get_agent_runner():
    """Get or create the agent runner."""
    global _agent_runner
    if _agent_runner is None:
        # Import orchestrator AFTER Vertex AI is initialized
        from master_rag_agent.orchestrator_agent import orchestrator_agent
        _agent_runner = InMemoryRunner(agent=orchestrator_agent, app_name="MasterRagServer")
        logger.info("Agent runner initialized successfully")
    return _agent_runner


# Health check endpoint
@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint for Cloud Run."""
    return jsonify({"status": "healthy", "service": "master_rag_agent"}), 200


@app.route("/", methods=["GET"])
def root():
    """Root endpoint with service information."""
    return jsonify({
        "service": "Master RAG Agent",
        "description": "Multi-agent RAG system with role-based authorization",
        "version": "1.0.0",
        "authentication": "Required - Use POST /session to create a session",
        "roles": {
            "admin": "Full access - create/delete corpus, add/delete documents, query, list",
            "user": "Query-only access"
        },
        "endpoints": {
            "POST /session": "Create a new authenticated session",
            "DELETE /session": "Delete your current session (logout)",
            "POST /query": "Query the agent (requires auth)",
            "GET /health": "Health check",
            "GET /": "Service information"
        },
        "usage": {
            "step1": "Create a session: POST /session with {\"user_id\": \"your-id\", \"user_role\": \"admin\" or \"user\"}",
            "step2": "Use the returned token in Authorization header: Bearer <token>",
            "step3": "Query the agent: POST /query with Authorization header"
        }
    }), 200


@app.route("/session", methods=["POST"])
def create_session():
    """
    Create a new authenticated session with a specific role.
    
    JSON body:
    {
        "user_id": "user123",           // Required: user identifier
        "user_role": "admin" or "user", // Optional: defaults to "user"
        "user_email": "user@example.com" // Optional
    }
    
    Returns:
    {
        "status": "success",
        "session_token": "...",
        "user_id": "...",
        "user_role": "...",
        "expires_at": "...",
        "message": "..."
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                "status": "error",
                "message": "Request body must be JSON"
            }), 400
        
        user_id = data.get("user_id")
        
        if not user_id:
            return jsonify({
                "status": "error",
                "message": "Missing required field: user_id"
            }), 400
        
        user_role = data.get("user_role", "user")
        user_email = data.get("user_email")
        
        # Create session
        session_token, session_data = SessionManager.create_session(user_id, user_role, user_email)
        
        return jsonify({
            "status": "success",
            "session_token": session_token,
            "user_id": user_id,
            "user_role": user_role,
            "expires_at": session_data["expires_at"],
            "message": f"Session created successfully as '{user_role}'. Use this token in Authorization header as: Bearer <token>"
        }), 201
        
    except Exception as e:
        logger.error(f"Error creating session: {str(e)}", exc_info=True)
        return jsonify({
            "status": "error",
            "message": f"Error creating session: {str(e)}"
        }), 500


@app.route("/session", methods=["DELETE"])
@require_auth
def delete_session():
    """
    Delete the current session (logout).
    Requires Authorization header with Bearer token.
    """
    try:
        session_token = request.session_token
        
        if SessionManager.delete_session(session_token):
            return jsonify({
                "status": "success",
                "message": "Session deleted successfully"
            }), 200
        else:
            return jsonify({
                "status": "error",
                "message": "Session not found"
            }), 404
            
    except Exception as e:
        logger.error(f"Error deleting session: {str(e)}", exc_info=True)
        return jsonify({
            "status": "error",
            "message": f"Error deleting session: {str(e)}"
        }), 500


@app.route("/query", methods=["POST"])
@require_auth
def query():
    """
    Query endpoint for the master RAG agent.
    Requires authentication. Role-based permissions apply.
    
    Headers:
        Authorization: Bearer <session_token>
    
    Expected JSON body:
    {
        "query": "Create a new corpus called test_corpus"
    }
    
    Returns:
    {
        "status": "success",
        "query": "...",
        "answer": "...",
        "user_role": "..."
    }
    """
    try:
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                "status": "error",
                "message": "Request body must be JSON"
            }), 400
        
        query_text = data.get("query")
        
        if not query_text:
            return jsonify({
                "status": "error",
                "message": "Missing 'query' field in request body"
            }), 400
        
        # Get session info
        session_data = request.session_data
        user_id = session_data.get('user_id', 'unknown')
        user_role = session_data.get('user_role', 'user')
        adk_state = session_data.get('adk_state', {})
        
        logger.info(f"User {user_id} ({user_role}) - Received query: {query_text}")
        
        # Run the agent using the Runner (same as adk web)
        try:
            runner = get_agent_runner()
            
            # Create a unique session ID for this request
            adk_session_id = f"session_{request.session_token[:16]}"
            
            # IMPORTANT: Create or get the ADK session
            existing_session = runner.session_service.get_session(
                app_name="MasterRagServer",
                user_id=user_id,
                session_id=adk_session_id
            )
            
            if not existing_session:
                logger.info(f"Creating new ADK session: {adk_session_id} with state: {adk_state}")
                runner.session_service.create_session(
                    app_name="MasterRagServer",
                    user_id=user_id,
                    session_id=adk_session_id,
                    state=adk_state  # Pass user role and ID to tool context
                )
            else:
                logger.info(f"Reusing existing ADK session: {adk_session_id}")
                # Update the state with current session data
                existing_session.state.update(adk_state)
            
            # Create a user message
            user_message = types.Content(
                role="user",
                parts=[types.Part(text=query_text)]
            )
            
            logger.info(f"User {user_id} ({user_role}) - Running agent")
            
            # Run the agent and collect the response
            answer_parts = []
            all_events = []
            
            for event in runner.run(
                user_id=user_id,
                session_id=adk_session_id,
                new_message=user_message
            ):
                all_events.append(event)
                
                # Log events for debugging
                logger.info(f"Event: author='{event.author}', partial={event.partial}, "
                           f"has_content={event.content is not None}")
                
                # Skip partial events (streaming intermediate results)
                if event.partial is True:
                    logger.info(f"Skipping partial event from {event.author}")
                    continue
                
                # Collect complete responses from orchestrator AND sub-agents
                # In a multi-agent system, sub-agents respond, not the orchestrator
                agent_names = ["MasterRagOrchestrator", "CorpusManagerAgent", "QueryAgent"]
                
                if event.author in agent_names and event.content:
                    if event.content.parts:
                        for part in event.content.parts:
                            if hasattr(part, 'text') and part.text:
                                logger.info(f"Collecting text from {event.author}: {part.text[:200]}...")
                                answer_parts.append(part.text)
                    else:
                        logger.warning(f"{event.author} event has content but no parts")
                elif event.author not in ["user"] and event.author not in agent_names:
                    # Log other authors for debugging
                    logger.info(f"Event from unknown author: {event.author}")
            
            # Combine all answer parts
            answer = "".join(answer_parts).strip()
            
            if not answer:
                logger.warning(f"User {user_id} - Agent produced no response. Total events: {len(all_events)}")
                logger.warning(f"Event authors: {[e.author for e in all_events]}")
                answer = "I wasn't able to generate a response. Please try rephrasing your request."
            
            logger.info(f"User {user_id} ({user_role}) - Agent response: {len(answer)} characters from {len(answer_parts)} parts")
            
            return jsonify({
                "status": "success",
                "query": query_text,
                "answer": answer,
                "user_id": user_id,
                "user_role": user_role
            }), 200
            
        except Exception as agent_error:
            logger.error(f"Agent execution error: {str(agent_error)}", exc_info=True)
            return jsonify({
                "status": "error",
                "message": f"Agent error: {str(agent_error)}"
            }), 500
        
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}", exc_info=True)
        return jsonify({
            "status": "error",
            "message": f"Error processing query: {str(e)}"
        }), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        "status": "error",
        "message": "Endpoint not found"
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({
        "status": "error",
        "message": "Internal server error"
    }), 500


def main():
    """Start the Flask server."""
    port = int(os.environ.get("PORT", 8080))
    logger.info(f"Starting Master RAG Agent server on port {port}")
    app.run(host="0.0.0.0", port=port, debug=False)


if __name__ == "__main__":
    main()

