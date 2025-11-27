"""
Test script to verify the Master RAG Agent System setup.

This script checks:
1. Environment variables are set correctly
2. Google Cloud authentication is working
3. Vertex AI is accessible
4. Agents are initialized properly
"""

import os
import sys


def check_environment_variables():
    """Check if required environment variables are set."""
    print("Checking environment variables...")
    
    required_vars = ["GOOGLE_CLOUD_PROJECT", "GOOGLE_CLOUD_LOCATION"]
    missing_vars = []
    
    for var in required_vars:
        value = os.environ.get(var)
        if not value:
            missing_vars.append(var)
            print(f"  ❌ {var}: Not set")
        else:
            print(f"  ✅ {var}: {value}")
    
    optional_vars = ["QUERY_CORPUS_NAME", "QUERY_DOCUMENT_NAME"]
    for var in optional_vars:
        value = os.environ.get(var)
        if value:
            print(f"  ℹ️  {var}: {value}")
        else:
            print(f"  ℹ️  {var}: Not set (optional)")
    
    if missing_vars:
        print(f"\n❌ Missing required variables: {', '.join(missing_vars)}")
        print("   Please set them in your .env file")
        return False
    
    print("✅ All required environment variables are set")
    return True


def check_google_cloud_auth():
    """Check if Google Cloud authentication is working."""
    print("\nChecking Google Cloud authentication...")
    
    try:
        from google.auth import default
        credentials, project = default()
        print(f"  ✅ Authenticated with project: {project}")
        return True
    except Exception as e:
        print(f"  ❌ Authentication failed: {str(e)}")
        print("   Run: gcloud auth application-default login")
        return False


def check_vertex_ai():
    """Check if Vertex AI is accessible."""
    print("\nChecking Vertex AI access...")
    
    try:
        import vertexai
        from google.cloud import aiplatform
        
        project_id = os.environ.get("GOOGLE_CLOUD_PROJECT")
        location = os.environ.get("GOOGLE_CLOUD_LOCATION")
        
        if not project_id or not location:
            print("  ❌ Cannot check Vertex AI - missing project/location")
            return False
        
        vertexai.init(project=project_id, location=location)
        print(f"  ✅ Vertex AI initialized successfully")
        print(f"     Project: {project_id}")
        print(f"     Location: {location}")
        return True
    except Exception as e:
        print(f"  ❌ Vertex AI initialization failed: {str(e)}")
        return False


def check_agent_imports():
    """Check if agents can be imported."""
    print("\nChecking agent imports...")
    
    try:
        from master_rag_agent import orchestrator_agent
        print("  ✅ Orchestrator agent imported successfully")
        
        from master_rag_agent.sub_agents.corpus_manager_agent import corpus_manager_agent
        print("  ✅ Corpus Manager agent imported successfully")
        
        from master_rag_agent.sub_agents.query_agent import query_agent
        print("  ✅ Query agent imported successfully")
        
        return True
    except ImportError as e:
        print(f"  ❌ Import failed: {str(e)}")
        print("   Make sure you're in the correct directory and dependencies are installed")
        return False
    except Exception as e:
        print(f"  ❌ Unexpected error: {str(e)}")
        return False


def check_dependencies():
    """Check if required dependencies are installed."""
    print("\nChecking dependencies...")
    
    required_packages = [
        "google.cloud.aiplatform",
        "google.adk",
        "vertexai",
        "dotenv",
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n❌ Missing packages: {', '.join(missing_packages)}")
        print("   Run: pip install -r requirements.txt")
        return False
    
    print("✅ All required packages are installed")
    return True


def test_basic_functionality():
    """Test basic functionality of the orchestrator."""
    print("\nTesting basic functionality...")
    
    try:
        from master_rag_agent import orchestrator_agent
        
        # Try a simple request
        print("  Testing list corpora request...")
        response = orchestrator_agent.run("List all available corpora")
        
        if response:
            print("  ✅ Orchestrator is working!")
            print(f"     Response preview: {str(response)[:100]}...")
            return True
        else:
            print("  ⚠️  Orchestrator returned empty response")
            return False
            
    except Exception as e:
        print(f"  ❌ Functionality test failed: {str(e)}")
        return False


def main():
    """Run all checks."""
    print("=" * 80)
    print("Master RAG Agent System - Setup Verification")
    print("=" * 80)
    
    results = {
        "dependencies": check_dependencies(),
        "environment": check_environment_variables(),
        "auth": check_google_cloud_auth(),
        "vertex_ai": check_vertex_ai(),
        "imports": check_agent_imports(),
        "functionality": test_basic_functionality(),
    }
    
    print("\n" + "=" * 80)
    print("Summary")
    print("=" * 80)
    
    all_passed = all(results.values())
    
    for check, passed in results.items():
        status = "✅" if passed else "❌"
        print(f"{status} {check.replace('_', ' ').title()}")
    
    print("=" * 80)
    
    if all_passed:
        print("\n🎉 All checks passed! Your setup is ready to use.")
        print("\nNext steps:")
        print("  1. Run: python example_usage.py")
        print("  2. Or try interactive mode: python example_usage.py --interactive")
        print("  3. Read QUICKSTART.md for usage examples")
        return 0
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        print("\nCommon solutions:")
        print("  1. Install dependencies: pip install -r requirements.txt")
        print("  2. Set up .env file: cp env.example .env")
        print("  3. Authenticate: gcloud auth application-default login")
        print("  4. Check README.md for detailed setup instructions")
        return 1


if __name__ == "__main__":
    sys.exit(main())

