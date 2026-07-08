"""Shared test fixtures with fakes so tests never require Ollama."""

from __future__ import annotations

import hashlib

import pytest

from keywordsmith.graph.nodes import KeywordNodes


class FakeEmbedder:
    """Deterministic hash-based embeddings; identical text -> identical vector."""

    def _vec(self, text: str) -> list[float]:
        h = hashlib.sha256(text.lower().strip().encode()).digest()
        return [b / 255.0 for b in h[:16]]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._vec(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._vec(text)


class FakeStore:
    """In-memory dedupe store honoring exact-match removal."""

    def __init__(self) -> None:
        self.persisted: dict[str, list[str]] = {}

    def dedupe(self, terms: list[str], threshold: float | None = None) -> list[str]:
        out: list[str] = []
        seen: set[str] = set()
        for t in terms:
            key = t.strip().lower()
            if key and key not in seen:
                seen.add(key)
                out.append(t)
        return out

    def persist(self, product: str, terms: list[str]) -> None:
        self.persisted[product] = terms


@pytest.fixture
def fake_nodes() -> KeywordNodes:
    """KeywordNodes wired entirely with fakes (no network, no Ollama)."""

    def seed_fn(context: str, n: int) -> list[str]:
        return ["organic face serum", "vitamin c serum", "face serum"][:n]

    def expand_fn(context: str, seeds: list[str], n: int) -> list[str]:
        return [
            "best organic face serum for dry skin",
            "vitamin c serum benefits",
            "face serum",  # duplicate of a seed to exercise dedupe
        ][:n]

    def score_fn(context: str, keywords: list[str]) -> list[dict]:
        return [
            {"term": k, "type": "short" if len(k.split()) < 3 else "long_tail",
             "score": round(0.9 - 0.05 * i, 2), "rationale": "relevant"}
            for i, k in enumerate(keywords)
        ]

    def seo_fn(context: str, keywords: list[str]) -> dict:
        return {
            "meta_title": "Vitamin C Face Serum | Brighten & Hydrate",
            "meta_description": "Shop our vitamin c face serum for brighter, "
            "hydrated skin. Lightweight, daily-use, dermatologist-friendly.",
        }

    def advise_fn(context: str, keywords: list[str]) -> dict:
        return {
            "recommended_keywords": keywords[:3],
            "suggestions": [
                "Write a blog post on vitamin C benefits for skin.",
                "Add FAQ schema targeting 'how to use vitamin c serum'.",
            ],
        }

    return KeywordNodes(
        seed_fn=seed_fn, expand_fn=expand_fn, score_fn=score_fn,
        seo_fn=seo_fn, advise_fn=advise_fn, store=FakeStore()
    )
