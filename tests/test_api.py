"""API tests with the graph dependency overridden by fakes."""

from __future__ import annotations

from fastapi.testclient import TestClient

from keywordsmith.api.deps import get_graph
from keywordsmith.api.main import app
from keywordsmith.graph.workflow import build_graph


def _client(fake_nodes) -> TestClient:
    app.dependency_overrides = {}
    graph = build_graph(fake_nodes)
    app.dependency_overrides[get_graph] = lambda: graph
    return TestClient(app)


def test_health():
    client = TestClient(app)
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert "hf_token_configured" in body


def test_generate_keywords(fake_nodes, monkeypatch):
    # Pretend a token is configured so the route's token gate passes; the graph
    # is still overridden with fakes so no real HuggingFace call happens.
    monkeypatch.setattr("keywordsmith.api.routes.has_token", lambda: True)
    client = _client(fake_nodes)
    payload = {
        "name": "GlowDrop Serum",
        "purpose": "brighten and hydrate skin",
        "ingredients": ["vitamin c", "hyaluronic acid"],
        "category": "skincare",
    }
    resp = client.post("/keywords", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    assert body["product"] == "GlowDrop Serum"
    assert body["count"] == len(body["keywords"])
    assert body["keywords"], "expected keywords in response"
    # SEO metadata is included in the response.
    assert body["meta_title"], "expected a meta title"
    assert body["meta_description"], "expected a meta description"
    # Recommendations + suggestions are included.
    assert body["recommended_keywords"], "expected recommended keywords"
    assert body["suggestions"], "expected suggestions"
    app.dependency_overrides = {}


def test_generate_keywords_validation_error():
    client = TestClient(app)
    resp = client.post("/keywords", json={"name": "x"})  # missing 'purpose'
    assert resp.status_code == 422


def test_generate_keywords_without_token(fake_nodes, monkeypatch):
    monkeypatch.setattr("keywordsmith.api.routes.has_token", lambda: False)
    client = _client(fake_nodes)
    resp = client.post(
        "/keywords", json={"name": "X", "purpose": "test"}
    )
    assert resp.status_code == 503
    app.dependency_overrides = {}


def test_upload_json_prefill():
    client = TestClient(app)
    content = b'{"name": "Serum X", "purpose": "brighten", "ingredients": ["vitamin c"]}'
    resp = client.post(
        "/upload", files={"file": ("product.json", content, "application/json")}
    )
    assert resp.status_code == 200
    fields = resp.json()["fields"]
    assert fields["name"] == "Serum X"
    assert fields["ingredients"] == ["vitamin c"]


def test_upload_text_becomes_description():
    client = TestClient(app)
    resp = client.post(
        "/upload",
        files={"file": ("my_product.txt", b"A lovely daily serum.", "text/plain")},
    )
    assert resp.status_code == 200
    fields = resp.json()["fields"]
    assert fields["description"] == "A lovely daily serum."
    assert fields["name"] == "My Product"  # derived from filename


def test_upload_invalid_json():
    client = TestClient(app)
    resp = client.post(
        "/upload", files={"file": ("bad.json", b"{not json", "application/json")}
    )
    assert resp.status_code == 400
