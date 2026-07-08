"""Tests for parsing helpers and the Chroma dedupe logic (via fake embedder)."""

from __future__ import annotations

from keywordsmith.chains.parsing import extract_json_array, parse_string_list


def test_parse_string_list_from_fenced_json():
    text = '```json\n["Face Serum", "face serum", "Vitamin C"]\n```'
    result = parse_string_list(text)
    assert result == ["face serum", "vitamin c"]  # lowercased + deduped


def test_extract_json_array_with_prose():
    text = 'Here you go:\n[{"term": "serum", "score": 0.9}]\nHope that helps!'
    result = extract_json_array(text)
    assert result == [{"term": "serum", "score": 0.9}]


def test_extract_json_array_failure_returns_empty():
    assert extract_json_array("no json here") == []


def test_chroma_dedupe_with_fake_embedder(tmp_path):
    # Imported inside the test to keep chromadb import local to this case.
    from keywordsmith.vectorstore.chroma_store import ChromaKeywordStore
    from tests.conftest import FakeEmbedder

    store = ChromaKeywordStore(
        embedder=FakeEmbedder(),
        persist_dir=str(tmp_path / "chroma"),
        collection="test_keywords",
    )
    terms = ["face serum", "face serum", "vitamin c serum", "  Face Serum "]
    deduped = store.dedupe(terms, threshold=0.999)
    # Exact + case-insensitive duplicates removed.
    lowered = [t.lower().strip() for t in deduped]
    assert lowered.count("face serum") == 1
    assert "vitamin c serum" in lowered
