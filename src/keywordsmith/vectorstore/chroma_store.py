"""Local persistent Chroma store used for semantic de-duplication of keywords.

Chroma runs embedded via ``PersistentClient`` (no server / no Docker). Embeddings
are produced by an injected embedder so the store can be unit-tested with a fake.
"""

from __future__ import annotations

import math
from typing import Protocol

import chromadb
from chromadb.config import Settings as ChromaSettings

from keywordsmith.config import get_settings


class Embedder(Protocol):
    """Anything exposing LangChain-style embedding methods."""

    def embed_documents(self, texts: list[str]) -> list[list[float]]: ...

    def embed_query(self, text: str) -> list[float]: ...


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


class ChromaKeywordStore:
    """Wraps a Chroma collection to store keyword embeddings and dedupe."""

    def __init__(self, embedder: Embedder, persist_dir: str | None = None,
                 collection: str | None = None) -> None:
        s = get_settings()
        self.embedder = embedder
        self.persist_dir = persist_dir or s.chroma_persist_dir
        self.collection_name = collection or s.chroma_collection
        self.client = chromadb.PersistentClient(
            path=self.persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False, allow_reset=True),
        )
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def dedupe(self, terms: list[str], threshold: float | None = None) -> list[str]:
        """Return terms with near-duplicates removed (semantic + exact).

        Two terms are considered duplicates when their cosine similarity is at or
        above ``threshold``. The first occurrence wins.
        """
        thr = threshold if threshold is not None else get_settings().dedupe_threshold
        unique_terms: list[str] = []
        seen_exact: set[str] = set()
        kept_vectors: list[list[float]] = []

        # Batch embed for efficiency.
        cleaned = [t.strip() for t in terms if t and t.strip()]
        if not cleaned:
            return []
        vectors = self.embedder.embed_documents(cleaned)

        for term, vec in zip(cleaned, vectors, strict=False):
            key = term.lower()
            if key in seen_exact:
                continue
            if any(_cosine(vec, kv) >= thr for kv in kept_vectors):
                continue
            seen_exact.add(key)
            kept_vectors.append(vec)
            unique_terms.append(term)

        return unique_terms

    def persist(self, product: str, terms: list[str]) -> None:
        """Store the final keyword set in Chroma for later retrieval/analytics."""
        cleaned = [t.strip() for t in terms if t and t.strip()]
        if not cleaned:
            return
        vectors = self.embedder.embed_documents(cleaned)
        ids = [f"{product.lower()}::{t.lower()}" for t in cleaned]
        self.collection.upsert(
            ids=ids,
            embeddings=vectors,
            documents=cleaned,
            metadatas=[{"product": product} for _ in cleaned],
        )

    def reset(self) -> None:
        """Drop and recreate the collection (mainly for tests)."""
        self.client.delete_collection(self.collection_name)
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"},
        )
