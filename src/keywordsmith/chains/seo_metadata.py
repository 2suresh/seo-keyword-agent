"""Chain that generates SEO meta title + description from product + keywords."""

from __future__ import annotations

from langchain_core.output_parsers import StrOutputParser

from keywordsmith.chains.parsing import extract_json_object
from keywordsmith.chains.prompts import SEO_PROMPT
from keywordsmith.llm import get_llm


def generate_seo_metadata(context: str, keywords: list[str]) -> dict:
    """Return {'meta_title': ..., 'meta_description': ...} for the product."""
    chain = SEO_PROMPT | get_llm() | StrOutputParser()
    raw = chain.invoke({"context": context, "keywords": ", ".join(keywords)})
    obj = extract_json_object(raw)
    return {
        "meta_title": str(obj.get("meta_title", "")).strip(),
        "meta_description": str(obj.get("meta_description", "")).strip(),
    }
