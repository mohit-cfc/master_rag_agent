"""
Master RAG Agent Orchestrator

This is the main orchestrator that delegates tasks to specialized sub-agents:
- Corpus Manager Agent: Handles corpus CRUD operations and document management
- Query Agent: Handles querying documents within corpora

All configuration (model, instruction) is centralized in config.py
Users can customize the orchestrator by editing config.py
"""

from google.adk.agents import Agent

from .sub_agents.corpus_manager_agent import corpus_manager_agent
from .sub_agents.query_agent import query_agent
from .config import (
    ORCHESTRATOR_MODEL,
    ORCHESTRATOR_INSTRUCTION,
)

orchestrator_agent = Agent(
    name="MasterRagOrchestrator",
    model=ORCHESTRATOR_MODEL,
    description="Main orchestrator for RAG operations - delegates to specialized sub-agents for corpus management and querying",
    sub_agents=[
        corpus_manager_agent,
        query_agent,
    ],
    instruction=ORCHESTRATOR_INSTRUCTION,
)
