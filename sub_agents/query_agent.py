"""
Query Agent Sub-Agent

This agent handles querying documents within a specific corpus.
The corpus name can be configured via environment variables or config.py

All configuration (model, instruction) is centralized in config.py
Users can customize this agent by editing config.py
"""

from google.adk.agents import Agent

from ..tools.rag_query import rag_query
from ..config import (
    QUERY_AGENT_MODEL,
    QUERY_AGENT_INSTRUCTION,  # This now includes the actual corpus name!
    QUERY_AGENT_DESCRIPTION,
)

query_agent = Agent(
    name="QueryAgent",
    model=QUERY_AGENT_MODEL,
    description=QUERY_AGENT_DESCRIPTION,
    tools=[
        rag_query,
    ],
    instruction=QUERY_AGENT_INSTRUCTION,
)

