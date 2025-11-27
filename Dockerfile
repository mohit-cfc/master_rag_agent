# Use Python 3.11 slim image as base
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the entire master_rag_agent directory structure
COPY __init__.py ./master_rag_agent/__init__.py
COPY agent.py ./master_rag_agent/agent.py
COPY orchestrator_agent.py ./master_rag_agent/orchestrator_agent.py
COPY config.py ./master_rag_agent/config.py
COPY server.py ./master_rag_agent/server.py
COPY auth.py ./master_rag_agent/auth.py

# Copy sub-agents
COPY sub_agents/ ./master_rag_agent/sub_agents/

# Copy tools
COPY tools/ ./master_rag_agent/tools/

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PORT=8080
ENV PYTHONPATH=/app

# Expose the port
EXPOSE 8080

# Use gunicorn for production server
# --workers 1: Single worker to maintain in-memory session state (for production, use Redis)
# --threads 8: Multiple threads for concurrent request handling
# --timeout 0: No timeout for long-running agent operations
CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 --timeout 0 --log-level info master_rag_agent.server:app

