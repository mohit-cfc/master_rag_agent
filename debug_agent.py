"""
Debug script to test the Master RAG Agent locally and see what events are generated.
Run from the adk-rag-agent-main directory: 

    python master_rag_agent/debug_agent.py

This script helps you test:
- Agent initialization
- Tool execution
- Role-based authorization
- Event flow
- Sub-agent delegation
"""

import sys
import os
import logging

# Add parent directory to path so we can import master_rag_agent
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from google.adk.runners import InMemoryRunner
from google.genai import types

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def test_agent(user_role="admin", test_query=None):
    """Test the agent execution with a specific role."""
    
    # Set environment variable for role
    os.environ["USER_ROLE"] = user_role
    os.environ["USER_ID"] = f"test_{user_role}"
    os.environ["USER_EMAIL"] = f"test_{user_role}@example.com"
    
    logger.info(f"Testing as: {user_role}")
    
    # Import after setting env vars
    from master_rag_agent.orchestrator_agent import orchestrator_agent
    
    # Create runner
    logger.info("Creating agent runner...")
    runner = InMemoryRunner(agent=orchestrator_agent, app_name="DebugTest")
    
    # Create a session with state (for authorization)
    logger.info("Creating session...")
    user_id = f"test_{user_role}"
    session_id = f"test_session_{user_role}"
    
    # State includes role information for authorization
    session_state = {
        "user_id": user_id,
        "user_role": user_role,
        "user_email": f"test_{user_role}@example.com"
    }
    
    # Create session using the correct API
    session = runner.session_service.create_session(
        app_name="DebugTest",
        user_id=user_id,
        session_id=session_id,
        state=session_state
    )
    logger.info(f"Session created: {session_id} with role: {user_role}")
    
    # Test queries based on role
    if test_query:
        queries = [test_query]
    elif user_role == "admin":
        queries = [
            "List all corpora",
            "Create a new corpus called test_debug_corpus",
        ]
    else:  # user role
        queries = [
            "List all corpora",  # This should fail
            "What documents are available?",  # This should work (if corpus exists)
        ]
    
    for query_text in queries:
        logger.info(f"\n{'='*80}")
        logger.info(f"Testing query: {query_text}")
        logger.info(f"{'='*80}")
        
        # Create user message
        user_message = types.Content(
            role="user",
            parts=[types.Part(text=query_text)]
        )
        
        # Run agent
        logger.info("Running agent...")
        answer_parts = []
        event_count = 0
        
        try:
            for event in runner.run(
                user_id=user_id,
                session_id=session_id,
                new_message=user_message
            ):
                event_count += 1
                logger.info(f"\n{'-'*60}")
                logger.info(f"Event #{event_count}:")
                logger.info(f"  Author: {event.author}")
                logger.info(f"  Partial: {event.partial}")
                logger.info(f"  Has content: {event.content is not None}")
                
                if event.content:
                    logger.info(f"  Content role: {event.content.role if hasattr(event.content, 'role') else 'N/A'}")
                    logger.info(f"  Content parts: {len(event.content.parts) if event.content.parts else 0}")
                    
                    if event.content.parts:
                        for i, part in enumerate(event.content.parts):
                            if hasattr(part, 'text') and part.text:
                                text_preview = part.text[:200] + "..." if len(part.text) > 200 else part.text
                                logger.info(f"  Part {i} text: {text_preview}")
                                
                                # Collect if from orchestrator and not partial
                                if event.author == "MasterRagOrchestrator" and not event.partial:
                                    answer_parts.append(part.text)
                                    logger.info(f"  ✅ Collected this part!")
                            elif hasattr(part, 'function_call'):
                                func_name = part.function_call.name if hasattr(part.function_call, 'name') else 'unknown'
                                logger.info(f"  Part {i}: Function call - {func_name}")
                            elif hasattr(part, 'function_response'):
                                logger.info(f"  Part {i}: Function response")
                                # Try to show function response
                                if hasattr(part.function_response, 'response'):
                                    logger.info(f"    Response: {str(part.function_response.response)[:200]}")
                
                logger.info(f"{'-'*60}\n")
        
        except Exception as e:
            logger.error(f"Error running agent: {e}", exc_info=True)
            continue
        
        # Show results
        logger.info(f"\n{'#'*80}")
        logger.info(f"RESULTS FOR: {query_text}")
        logger.info(f"  Total events: {event_count}")
        logger.info(f"  Answer parts collected: {len(answer_parts)}")
        
        if answer_parts:
            final_answer = "".join(answer_parts).strip()
            logger.info(f"  Final answer length: {len(final_answer)} characters")
            logger.info(f"\nFinal Answer:")
            logger.info(f"{'='*80}")
            logger.info(final_answer)
            logger.info(f"{'='*80}")
        else:
            logger.warning("❌ No answer parts were collected!")
        logger.info(f"{'#'*80}\n")


def main():
    """Main test function."""
    print("\n" + "="*80)
    print("Master RAG Agent - Debug Script")
    print("="*80 + "\n")
    
    print("This script will test the agent with different roles:")
    print("1. Admin role - should have full access")
    print("2. User role - should only be able to query")
    print()
    
    choice = input("Choose test:\n  1. Test as ADMIN\n  2. Test as USER\n  3. Custom query as ADMIN\n  4. Custom query as USER\n  5. Both roles\n\nChoice [1-5]: ").strip()
    
    if choice == "1":
        test_agent(user_role="admin")
    elif choice == "2":
        test_agent(user_role="user")
    elif choice == "3":
        query = input("Enter your query: ").strip()
        test_agent(user_role="admin", test_query=query)
    elif choice == "4":
        query = input("Enter your query: ").strip()
        test_agent(user_role="user", test_query=query)
    elif choice == "5":
        print("\n" + "="*80)
        print("Testing as ADMIN")
        print("="*80)
        test_agent(user_role="admin")
        
        print("\n" + "="*80)
        print("Testing as USER")
        print("="*80)
        test_agent(user_role="user")
    else:
        print("Invalid choice")
        return


if __name__ == "__main__":
    main()

