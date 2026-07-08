"""Chain that recommends primary keywords and actionable SEO suggestions."""

from __future__ import annotations

from langchain_core.output_parsers import StrOutputParser

from keywordsmith.chains.parsing import extract_json_object
from keywordsmith.chains.prompts import ADVISE_PROMPT
from keywordsmith.llm import get_llm


def _clean_list(value) -> list[str]:
    if not isinstance(value, list):
        return []
    out: list[str] = []
    seen: set[str] = set()
    for item in value:
        s = str(item).strip()
        key = s.lower()
        if s and key not in seen:
            seen.add(key)
            out.append(s)
    return out


def generate_recommendations(context: str, keywords: list[str]) -> dict:
    """Return {'recommended_keywords': [...], 'suggestions': [...]}."""
    chain = ADVISE_PROMPT | get_llm() | StrOutputParser()
    raw = chain.invoke({"context": context, "keywords": ", ".join(keywords)})
    obj = extract_json_object(raw)
    return {
        "recommended_keywords": _clean_list(obj.get("recommended_keywords")),
        "suggestions": _clean_list(obj.get("suggestions")),
    }
