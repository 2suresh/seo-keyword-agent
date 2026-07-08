"""LangGraph node implementations.

Nodes are grouped in a class so their dependencies (LLM chains + the Chroma
store) can be injected. This keeps the graph unit-testable with fakes and avoids
importing Ollama at test time.
"""

from __future__ import annotations

from collections.abc import Callable

from keywordsmith.config import get_settings
from keywordsmith.graph.state import KeywordState
from keywordsmith.schemas import Keyword, KeywordType

# Dependency signatures
SeedFn = Callable[[str, int], list[str]]
ExpandFn = Callable[[str, list[str], int], list[str]]
ScoreFn = Callable[[str, list[str]], list[dict]]
SeoFn = Callable[[str, list[str]], dict]
AdviseFn = Callable[[str, list[str]], dict]

# Number of top keywords fed to the SEO metadata + advise steps.
SEO_KEYWORD_CONTEXT = 15


class DedupeStore:
    """Minimal protocol the nodes need from the vector store."""

    def dedupe(self, terms: list[str], threshold: float | None = None) -> list[str]:  # noqa: D401
        raise NotImplementedError

    def persist(self, product: str, terms: list[str]) -> None:
        raise NotImplementedError


def _coerce_keyword(raw: dict) -> Keyword | None:
    """Turn a scoring dict into a validated Keyword, or None if unusable."""
    term = str(raw.get("term", "")).strip().lower()
    if not term:
        return None
    kind = str(raw.get("type", "")).strip().lower()
    ktype = KeywordType.LONG_TAIL if "long" in kind else KeywordType.SHORT
    if kind not in ("short", "long_tail"):
        ktype = KeywordType.LONG_TAIL if len(term.split()) >= 3 else KeywordType.SHORT
    try:
        score = float(raw.get("score", 0.5))
    except (TypeError, ValueError):
        score = 0.5
    score = max(0.0, min(1.0, score))
    rationale = str(raw.get("rationale", "")).strip()
    return Keyword(term=term, type=ktype, score=score, rationale=rationale)


class KeywordNodes:
    """Holds injected dependencies and exposes graph node callables."""

    def __init__(self, seed_fn: SeedFn, expand_fn: ExpandFn, score_fn: ScoreFn,
                 seo_fn: SeoFn, advise_fn: AdviseFn, store: DedupeStore) -> None:
        self.seed_fn = seed_fn
        self.expand_fn = expand_fn
        self.score_fn = score_fn
        self.seo_fn = seo_fn
        self.advise_fn = advise_fn
        self.store = store

    # --- nodes ---------------------------------------------------------------
    def ingest(self, state: KeywordState) -> KeywordState:
        return {"context": state["product"].to_context()}

    def seed(self, state: KeywordState) -> KeywordState:
        n = get_settings().seed_keywords
        return {"seeds": self.seed_fn(state["context"], n)}

    def expand(self, state: KeywordState) -> KeywordState:
        s = get_settings()
        # Generate a healthy pool (independent of the final cap) so that after
        # de-duplication we still comfortably reach the minimum keyword count.
        expanded = self.expand_fn(state["context"], state.get("seeds", []), s.max_keywords)
        return {"expanded": expanded}

    def merge(self, state: KeywordState) -> KeywordState:
        candidates = list(state.get("seeds", [])) + list(state.get("expanded", []))
        return {"candidates": candidates}

    def dedupe(self, state: KeywordState) -> KeywordState:
        # Cap the final set at max_keywords; the larger candidate pool above
        # helps ensure we stay at or above min_keywords after de-duplication.
        deduped = self.store.dedupe(state.get("candidates", []))
        return {"deduped": deduped[: get_settings().max_keywords]}

    def rank(self, state: KeywordState) -> KeywordState:
        terms = state.get("deduped", [])
        if not terms:
            return {"keywords": []}
        raw = self.score_fn(state["context"], terms)
        scored = {r.get("term", "").strip().lower(): r for r in raw if isinstance(r, dict)}

        keywords: list[Keyword] = []
        for term in terms:
            kw = _coerce_keyword(scored.get(term, {"term": term}))
            if kw is not None:
                keywords.append(kw)
        keywords.sort(key=lambda k: k.score, reverse=True)

        # Best-effort persistence for later retrieval/analytics.
        try:
            self.store.persist(state["product"].name, [k.term for k in keywords])
        except Exception:  # noqa: BLE001 - persistence must never break a request
            pass

        return {"keywords": keywords}

    def seo(self, state: KeywordState) -> KeywordState:
        keywords = state.get("keywords", [])
        if not keywords:
            return {"meta_title": "", "meta_description": ""}
        top_terms = [k.term for k in keywords[:SEO_KEYWORD_CONTEXT]]
        try:
            meta = self.seo_fn(state["context"], top_terms)
        except Exception:  # noqa: BLE001 - metadata is best-effort, never fatal
            meta = {}
        return {
            "meta_title": str(meta.get("meta_title", "")).strip(),
            "meta_description": str(meta.get("meta_description", "")).strip(),
        }

    def advise(self, state: KeywordState) -> KeywordState:
        keywords = state.get("keywords", [])
        if not keywords:
            return {"recommended_keywords": [], "suggestions": []}
        top_terms = [k.term for k in keywords[:SEO_KEYWORD_CONTEXT]]
        try:
            advice = self.advise_fn(state["context"], top_terms)
        except Exception:  # noqa: BLE001 - advice is best-effort, never fatal
            advice = {}
        rec = advice.get("recommended_keywords") or []
        sug = advice.get("suggestions") or []
        # Fall back to the top-scoring keywords if the model returned none.
        if not rec:
            rec = top_terms[:8]
        return {
            "recommended_keywords": [str(x).strip() for x in rec if str(x).strip()],
            "suggestions": [str(x).strip() for x in sug if str(x).strip()],
        }
