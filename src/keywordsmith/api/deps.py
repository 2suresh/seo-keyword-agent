"""FastAPI dependencies: lazily build and cache the compiled graph + nodes."""

from __future__ import annotations

from functools import lru_cache

from keywordsmith.graph.nodes import KeywordNodes
from keywordsmith.graph.workflow import build_graph, default_nodes


@lru_cache
def get_nodes() -> KeywordNodes:
    """Cached KeywordNodes wired to real Ollama + Chroma dependencies."""
    return default_nodes()


@lru_cache
def get_graph():
    """Cached compiled LangGraph app."""
    return build_graph(get_nodes())
