"""Chain that generates seed keywords from product context."""

from __future__ import annotations

from langchain_core.output_parsers import StrOutputParser

from keywordsmith.chains.parsing import parse_string_list
from keywordsmith.chains.prompts import SEED_PROMPT
from keywordsmith.llm import get_llm


def generate_seed_keywords(context: str, n: int) -> list[str]:
    """Run the seed-keyword chain and return a list of lowercase terms."""
    chain = SEED_PROMPT | get_llm() | StrOutputParser()
    raw = chain.invoke({"context": context, "n": n})
    return parse_string_list(raw)[:n]
