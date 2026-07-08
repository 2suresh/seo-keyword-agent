"""End-to-end graph tests using injected fakes."""

from __future__ import annotations

from keywordsmith.graph.workflow import build_graph, run_workflow
from keywordsmith.schemas import ProductInput, SeoResult

PRODUCT = ProductInput(
    name="GlowDrop Serum",
    purpose="brighten and hydrate skin",
    ingredients=["vitamin c", "hyaluronic acid"],
    category="skincare",
    target_audience="people with dry skin",
)


def test_graph_runs_and_ranks(fake_nodes):
    graph = build_graph(fake_nodes)
    final = graph.invoke({"product": PRODUCT})
    keywords = final["keywords"]

    assert keywords, "expected at least one keyword"
    # Scores are sorted descending.
    scores = [k.score for k in keywords]
    assert scores == sorted(scores, reverse=True)


def test_dedupe_removes_duplicate_terms(fake_nodes):
    graph = build_graph(fake_nodes)
    final = graph.invoke({"product": PRODUCT})
    terms = [k.term for k in final["keywords"]]
    assert len(terms) == len(set(terms)), "duplicates should be removed"


def test_run_workflow_returns_result(fake_nodes):
    result = run_workflow(PRODUCT, nodes=fake_nodes)
    assert isinstance(result, SeoResult)
    assert result.product == "GlowDrop Serum"
    assert result.count == len(result.keywords)


def test_graph_generates_seo_metadata(fake_nodes):
    graph = build_graph(fake_nodes)
    final = graph.invoke({"product": PRODUCT})
    assert final["meta_title"], "expected a meta title"
    assert final["meta_description"], "expected a meta description"


def test_graph_generates_recommendations(fake_nodes):
    result = run_workflow(PRODUCT, nodes=fake_nodes)
    assert result.recommended_keywords, "expected recommended keywords"
    assert result.suggestions, "expected SEO suggestions"
