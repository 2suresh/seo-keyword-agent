"""Prompt templates for the keyword chains."""

from langchain_core.prompts import ChatPromptTemplate

SEED_SYSTEM = (
    "You are an expert SEO strategist. Given structured product information, "
    "produce concise, high-intent SEO seed keywords a real shopper would search. "
    "Prefer commercial and informational intent. Avoid brand-only terms unless the "
    "brand is well known. Return ONLY a JSON array of lowercase strings, no prose."
)

SEED_PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", SEED_SYSTEM),
        (
            "human",
            "Product information:\n{context}\n\n"
            "Return exactly {n} seed keywords as a JSON array of strings.",
        ),
    ]
)

EXPAND_SYSTEM = (
    "You are an expert SEO strategist specializing in long-tail keyword expansion. "
    "Given seed keywords and product context, generate additional long-tail variations, "
    "questions, and modifiers (use-case, audience, benefit, comparison, 'best', 'how to'). "
    "Return ONLY a JSON array of lowercase strings, no prose."
)

EXPAND_PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", EXPAND_SYSTEM),
        (
            "human",
            "Product information:\n{context}\n\n"
            "Seed keywords:\n{seeds}\n\n"
            "Generate up to {n} long-tail keywords as a JSON array of strings.",
        ),
    ]
)

RANK_SYSTEM = (
    "You are an SEO analyst. Score each keyword for relevance to the product and "
    "likely search intent on a scale of 0 to 1. Classify each as 'short' (1-2 words) "
    "or 'long_tail' (3+ words). Give a short rationale (max 12 words). "
    "Return ONLY a JSON array of objects with keys: term, type, score, rationale."
)

RANK_PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", RANK_SYSTEM),
        (
            "human",
            "Product information:\n{context}\n\n"
            "Keywords to score:\n{keywords}\n\n"
            "Return the JSON array now.",
        ),
    ]
)

SEO_SYSTEM = (
    "You are an SEO copywriter. Using the product information and the top keywords, "
    "write a compelling, keyword-rich page title and meta description. "
    "The meta_title should be <= 60 characters. The meta_description should be "
    "<= 155 characters and read naturally. "
    "Return ONLY a JSON object with keys: meta_title, meta_description."
)

SEO_PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", SEO_SYSTEM),
        (
            "human",
            "Product information:\n{context}\n\n"
            "Top keywords:\n{keywords}\n\n"
            "Return the JSON object now.",
        ),
    ]
)

ADVISE_SYSTEM = (
    "You are a senior SEO consultant. From the product information and its candidate "
    "keywords, pick the strongest keywords to prioritize and give practical, actionable "
    "SEO suggestions. "
    "recommended_keywords: 5-8 primary target keywords (highest ROI, clear intent). "
    "suggestions: 4-6 short, concrete tips (content ideas, on-page, internal linking, "
    "topics to cover). Each suggestion is one sentence. "
    "Return ONLY a JSON object with keys: recommended_keywords (array of strings), "
    "suggestions (array of strings)."
)

ADVISE_PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", ADVISE_SYSTEM),
        (
            "human",
            "Product information:\n{context}\n\n"
            "Candidate keywords:\n{keywords}\n\n"
            "Return the JSON object now.",
        ),
    ]
)
