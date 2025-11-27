"""
Example usage of the Master RAG Agent System

This script demonstrates how to interact with the orchestrator agent
which delegates tasks to specialized sub-agents.
"""

from master_rag_agent import orchestrator_agent

def main():
    """Run example interactions with the Master RAG Agent."""
    
    print("=" * 80)
    print("Master RAG Agent System - Example Usage")
    print("=" * 80)
    print()
    
    # Example 1: List available corpora (delegated to Corpus Manager Agent)
    print("Example 1: Listing available corpora")
    print("-" * 80)
    response = orchestrator_agent.run("List all available corpora")
    print(response)
    print()
    
    # Example 2: Create a new corpus (delegated to Corpus Manager Agent)
    print("Example 2: Creating a new corpus")
    print("-" * 80)
    response = orchestrator_agent.run("Create a new corpus called 'example_corpus'")
    print(response)
    print()
    
    # Example 3: Add data to a corpus (delegated to Corpus Manager Agent)
    print("Example 3: Adding data to a corpus")
    print("-" * 80)
    # Note: Replace with your actual Google Drive URL or GCS path
    response = orchestrator_agent.run(
        "Add the document from this URL to example_corpus: https://drive.google.com/file/d/YOUR_FILE_ID/view"
    )
    print(response)
    print()
    
    # Example 4: Query information from a corpus (delegated to Query Agent)
    print("Example 4: Querying information from a corpus")
    print("-" * 80)
    response = orchestrator_agent.run(
        "Search in example_corpus for information about project deadlines"
    )
    print(response)
    print()
    
    # Example 5: Delete a document (delegated to Corpus Manager Agent)
    print("Example 5: Deleting a document from a corpus")
    print("-" * 80)
    # Note: Replace with actual document ID
    response = orchestrator_agent.run(
        "Delete document 'DOCUMENT_ID' from example_corpus"
    )
    print(response)
    print()
    
    # Example 6: Delete a corpus (delegated to Corpus Manager Agent)
    print("Example 6: Deleting a corpus")
    print("-" * 80)
    response = orchestrator_agent.run(
        "Delete the corpus example_corpus"
    )
    print(response)
    print()


def interactive_mode():
    """Run the agent in interactive mode."""
    print("=" * 80)
    print("Master RAG Agent System - Interactive Mode")
    print("=" * 80)
    print()
    print("You can ask the orchestrator to:")
    print("  - Manage corpora (create, list, delete)")
    print("  - Add data to corpora")
    print("  - Query information from corpora")
    print("  - Delete documents from corpora")
    print()
    print("Type 'quit' or 'exit' to stop")
    print("=" * 80)
    print()
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("Goodbye!")
                break
            
            if not user_input:
                continue
            
            print()
            print("Agent: ", end="")
            response = orchestrator_agent.run(user_input)
            print(response)
            print()
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")
            print()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        interactive_mode()
    else:
        main()

