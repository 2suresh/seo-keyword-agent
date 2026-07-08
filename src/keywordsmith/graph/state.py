"""Shared state passed between LangGraph nodes."""

from __future__ import annotations

from typing import TypedDict

from keywordsmith.schemas import Keyword, ProductInput


class KeywordState(TypedDict, total=False):
    """State threaded through the keyword-generation graph."""

    product: ProductInput
    context: str
    seeds: list[str]
    expanded: list[str]
    candidates: list[str]  # seeds + expanded, before dedupe
    deduped: list[str]
    keywords: list[Keyword]  # final ranked output
    meta_title: str
    meta_description: str
    recommended_keywords: list[str]
    suggestions: list[str]
