"""Chains that expand seeds into long-tail keywords and score the final set."""

from __future__ import annotations

from langchain_core.output_parsers import StrOutputParser

from keywordsmith.chains.parsing import extract_json_array, parse_string_list
from keywordsmith.chains.prompts import EXPAND_PROMPT, RANK_PROMPT
from keywordsmith.llm import get_llm


def expand_keywords(context: str, seeds: list[str], n: int) -> list[str]:
    """Generate long-tail keyword variations from seeds."""
    chain = EXPAND_PROMPT | get_llm() | StrOutputParser()
    raw = chain.invoke(
        {"context": context, "seeds": ", ".join(seeds), "n": n}
    )
    return parse_string_list(raw)[:n]


def score_keywords(context: str, keywords: list[str]) -> list[dict]:
    """Score and classify keywords. Returns raw dicts (term/type/score/rationale)."""
    chain = RANK_PROMPT | get_llm() | StrOutputParser()
    raw = chain.invoke({"context": context, "keywords": ", ".join(keywords)})
    return extract_json_array(raw)
