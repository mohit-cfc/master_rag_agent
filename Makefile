# ==============================================================================
# Master RAG Agent - Makefile
# ==============================================================================

# ==============================================================================
# Installation & Setup
# ==============================================================================

# Install dependencies
install:
	@command -v uv >/dev/null 2>&1 || { echo "uv is not installed. Installing uv..."; curl -LsSf https://astral.sh/uv/install.sh | sh; }
	uv sync

# ==============================================================================
# Local Development & Testing
# ==============================================================================

# Launch ADK web playground
playground:
	@echo "==============================================================================="
	@echo "| 🚀 Starting Master RAG Agent playground...                                  |"
	@echo "|                                                                             |"
	@echo "| 💡 Try asking:                                                              |"
	@echo "|    - 'List all corpora' (admin only)                                       |"
	@echo "|    - 'Create a corpus called test_corpus' (admin only)                     |"
	@echo "|    - 'Query the document about [topic]' (all users)                        |"
	@echo "|                                                                             |"
	@echo "| 🔐 Role: Check your .env file for USER_ROLE setting                         |"
	@echo "==============================================================================="
	@source .env 2>/dev/null || true; uv run adk web . --port 8501

# Test as admin
test-admin:
	@echo "🔑 Testing as ADMIN..."
	USER_ROLE=admin USER_ID=test_admin uv run adk web . --port 8501

# Test as user
test-user:
	@echo "👤 Testing as USER..."
	USER_ROLE=user USER_ID=test_user uv run adk web . --port 8501

# Run debug script
debug:
	python debug_agent.py

# Run authorization tests
test-auth:
	./test_authorization.sh

# ==============================================================================
# Cloud Run Deployment
# ==============================================================================

# Deploy to Cloud Run
deploy:
	@if [ -z "$$GOOGLE_CLOUD_PROJECT" ]; then \
		echo "❌ Error: GOOGLE_CLOUD_PROJECT not set"; \
		echo "Run: export GOOGLE_CLOUD_PROJECT='your-project-id'"; \
		exit 1; \
	fi
	@if [ -z "$$GOOGLE_CLOUD_LOCATION" ]; then \
		echo "❌ Error: GOOGLE_CLOUD_LOCATION not set"; \
		echo "Run: export GOOGLE_CLOUD_LOCATION='asia-south1'"; \
		exit 1; \
	fi
	@echo "🚀 Deploying to Cloud Run..."
	@echo "   Project: $$GOOGLE_CLOUD_PROJECT"
	@echo "   Region: $$GOOGLE_CLOUD_LOCATION"
	./deploy.sh

# Quick deploy (for redeployments)
redeploy:
	./deploy.sh

# ==============================================================================
# Development Tools
# ==============================================================================

# Format code
format:
	black .
	ruff check . --fix

# Lint code
lint:
	ruff check .
	black . --check

# Clean generated files
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".venv" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete

# ==============================================================================
# Help
# ==============================================================================

help:
	@echo "Master RAG Agent - Available Commands"
	@echo ""
	@echo "Setup:"
	@echo "  make install         Install dependencies"
	@echo ""
	@echo "Local Testing:"
	@echo "  make playground      Launch ADK web (uses .env for role)"
	@echo "  make test-admin      Test as admin user"
	@echo "  make test-user       Test as regular user"
	@echo "  make test-auth       Run authorization test script"
	@echo "  make debug           Run debug script"
	@echo ""
	@echo "Deployment:"
	@echo "  make deploy          Deploy to Cloud Run (set GOOGLE_CLOUD_PROJECT/LOCATION first)"
	@echo "  make redeploy        Quick redeploy"
	@echo ""
	@echo "Development:"
	@echo "  make format          Format code with black and ruff"
	@echo "  make lint            Check code quality"
	@echo "  make clean           Remove generated files"
	@echo ""

.PHONY: install playground test-admin test-user debug test-auth deploy redeploy format lint clean help

