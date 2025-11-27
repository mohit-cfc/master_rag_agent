"""
Corpus Manager Sub-Agent

This agent handles all corpus management operations including:
- Creating new corpora
- Deleting corpora
- Listing available corpora
- Adding data to corpora
- Deleting documents from corpora

All configuration (model, instruction) is centralized in config.py
Users can customize this agent by editing config.py
"""

from google.adk.agents import Agent

from ..tools.add_data import add_data
from ..tools.create_corpus import create_corpus
from ..tools.delete_corpus import delete_corpus
from ..tools.delete_document import delete_document
from ..tools.list_corpora import list_corpora
from ..config import (
    CORPUS_MANAGER_MODEL,
    CORPUS_MANAGER_INSTRUCTION,
    CORPUS_MANAGER_DESCRIPTION,
)

corpus_manager_agent = Agent(
    name="CorpusManagerAgent",
    model=CORPUS_MANAGER_MODEL,
    description=CORPUS_MANAGER_DESCRIPTION,
    tools=[
        create_corpus,
        delete_corpus,
        list_corpora,
        add_data,
        delete_document,
    ],
    instruction=CORPUS_MANAGER_INSTRUCTION,
)

