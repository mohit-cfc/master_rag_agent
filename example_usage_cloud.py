"""
Example usage of the deployed Master RAG Agent on Cloud Run.
This script demonstrates how to interact with the deployed agent.

Prerequisites:
1. Deploy the agent: ./deploy.sh
2. Get the service URL
3. Run this script: python example_usage_cloud.py
"""

import os
import requests
import json
from typing import Optional

# Configure your Cloud Run service URL
SERVICE_URL = os.environ.get(
    "MASTER_RAG_SERVICE_URL",
    "https://master-rag-agent-XXXXX-uc.a.run.app"  # Replace with your actual URL
)


class MasterRagClient:
    """Client for interacting with the Master RAG Agent API."""
    
    def __init__(self, service_url: str):
        self.service_url = service_url.rstrip('/')
        self.session_token: Optional[str] = None
        self.user_id: Optional[str] = None
        self.user_role: Optional[str] = None
    
    def health_check(self) -> dict:
        """Check if the service is healthy."""
        response = requests.get(f"{self.service_url}/health")
        response.raise_for_status()
        return response.json()
    
    def create_session(self, user_id: str, user_role: str = "user", user_email: Optional[str] = None) -> dict:
        """
        Create a new session.
        
        Args:
            user_id: User identifier
            user_role: "admin" or "user"
            user_email: Optional user email
        
        Returns:
            Session data including token
        """
        data = {
            "user_id": user_id,
            "user_role": user_role,
        }
        if user_email:
            data["user_email"] = user_email
        
        response = requests.post(
            f"{self.service_url}/session",
            json=data,
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        result = response.json()
        
        # Store session info
        self.session_token = result.get("session_token")
        self.user_id = user_id
        self.user_role = user_role
        
        return result
    
    def delete_session(self) -> dict:
        """Delete the current session (logout)."""
        if not self.session_token:
            raise ValueError("No active session")
        
        response = requests.delete(
            f"{self.service_url}/session",
            headers={"Authorization": f"Bearer {self.session_token}"}
        )
        response.raise_for_status()
        result = response.json()
        
        # Clear session info
        self.session_token = None
        self.user_id = None
        self.user_role = None
        
        return result
    
    def query(self, query_text: str) -> dict:
        """
        Send a query to the agent.
        
        Args:
            query_text: The query to send
        
        Returns:
            Agent response
        """
        if not self.session_token:
            raise ValueError("No active session. Call create_session() first.")
        
        response = requests.post(
            f"{self.service_url}/query",
            json={"query": query_text},
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.session_token}"
            }
        )
        response.raise_for_status()
        return response.json()


def main():
    """Example usage of the Master RAG Agent."""
    
    print("=" * 80)
    print("Master RAG Agent - Cloud Run Example")
    print("=" * 80)
    print()
    
    # Initialize client
    client = MasterRagClient(SERVICE_URL)
    
    # Health check
    print("1️⃣  Health Check")
    print("-" * 80)
    try:
        health = client.health_check()
        print(f"✅ Service is healthy: {health}")
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return
    print()
    
    # Example 1: Admin session
    print("2️⃣  Testing as ADMIN")
    print("-" * 80)
    try:
        # Create admin session
        session = client.create_session(
            user_id="demo_admin",
            user_role="admin",
            user_email="admin@example.com"
        )
        print(f"✅ Admin session created")
        print(f"   User: {session['user_id']}")
        print(f"   Role: {session['user_role']}")
        print(f"   Token: {session['session_token'][:20]}...")
        print()
        
        # Test admin capabilities
        print("   Testing admin capabilities:")
        
        # List corpora
        print("   → List corpora...")
        result = client.query("List all available corpora")
        print(f"     Status: {result['status']}")
        print(f"     Answer preview: {result['answer'][:200]}...")
        print()
        
        # Create corpus
        print("   → Create test corpus...")
        result = client.query("Create a new corpus called demo_test_corpus")
        print(f"     Status: {result['status']}")
        print(f"     Answer preview: {result['answer'][:200]}...")
        print()
        
        # Logout
        client.delete_session()
        print("   ✅ Admin logged out")
        
    except Exception as e:
        print(f"   ❌ Admin test failed: {e}")
    print()
    
    # Example 2: User session
    print("3️⃣  Testing as USER")
    print("-" * 80)
    try:
        # Create user session
        session = client.create_session(
            user_id="demo_user",
            user_role="user",
            user_email="user@example.com"
        )
        print(f"✅ User session created")
        print(f"   User: {session['user_id']}")
        print(f"   Role: {session['user_role']}")
        print(f"   Token: {session['session_token'][:20]}...")
        print()
        
        # Test user capabilities
        print("   Testing user capabilities:")
        
        # Try to list corpora (should fail)
        print("   → Try to list corpora (should be denied)...")
        result = client.query("List all corpora")
        print(f"     Status: {result['status']}")
        print(f"     Answer: {result['answer'][:200]}...")
        print()
        
        # Try to create corpus (should fail)
        print("   → Try to create corpus (should be denied)...")
        result = client.query("Create a corpus called test")
        print(f"     Status: {result['status']}")
        print(f"     Answer: {result['answer'][:200]}...")
        print()
        
        # Query documents (should work if corpus exists)
        print("   → Query documents (should work)...")
        result = client.query("What information is available in the documents?")
        print(f"     Status: {result['status']}")
        print(f"     Answer: {result['answer'][:200]}...")
        print()
        
        # Logout
        client.delete_session()
        print("   ✅ User logged out")
        
    except Exception as e:
        print(f"   ❌ User test failed: {e}")
    print()
    
    print("=" * 80)
    print("✅ Example completed!")
    print("=" * 80)


if __name__ == "__main__":
    main()

