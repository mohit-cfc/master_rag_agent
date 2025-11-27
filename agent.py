"""
Master RAG Agent - Main agent file for ADK web interface.

This file exposes the root_agent for the ADK web server.
"""

from .orchestrator_agent import orchestrator_agent

# ADK web interface looks for 'root_agent' in agent.py
root_agent = orchestrator_agent

__all__ = ["root_agent"]

