"""Builds and compiles the LangGraph keyword-generation workflow.

Flow:
    ingest -> seed -> expand -> merge -> dedupe -> rank -> seo -> advise -> END
"""

from __future__ import annotations

from langgraph.graph import END, StateGraph

from keywordsmith.chains.expand_keywords import expand_keywords, score_keywords
from keywordsmith.chains.recommendations import generate_recommendations
from keywordsmith.chains.seed_keywords import generate_seed_keywords
from keywordsmith.chains.seo_metadata import generate_seo_metadata
from keywordsmith.graph.nodes import (
    AdviseFn,
    ExpandFn,
    KeywordNodes,
    ScoreFn,
    SeedFn,
    SeoFn,
)
from keywordsmith.graph.state import KeywordState
from keywordsmith.schemas import ProductInput, SeoResult


def build_graph(nodes: KeywordNodes):
    """Compile a StateGraph from an injected KeywordNodes instance."""
    g = StateGraph(KeywordState)
    g.add_node("ingest", nodes.ingest)
    g.add_node("seed", nodes.seed)
    g.add_node("expand", nodes.expand)
    g.add_node("merge", nodes.merge)
    g.add_node("dedupe", nodes.dedupe)
    g.add_node("rank", nodes.rank)
    g.add_node("seo", nodes.seo)
    g.add_node("advise", nodes.advise)

    g.set_entry_point("ingest")
    g.add_edge("ingest", "seed")
    g.add_edge("seed", "expand")
    g.add_edge("expand", "merge")
    g.add_edge("merge", "dedupe")
    g.add_edge("dedupe", "rank")
    g.add_edge("rank", "seo")
    g.add_edge("seo", "advise")
    g.add_edge("advise", END)
    return g.compile()


def default_nodes(
    seed_fn: SeedFn | None = None,
    expand_fn: ExpandFn | None = None,
    score_fn: ScoreFn | None = None,
    seo_fn: SeoFn | None = None,
    advise_fn: AdviseFn | None = None,
    store=None,
) -> KeywordNodes:
    """Assemble KeywordNodes with real (HuggingFace + Chroma) defaults.

    Imports of the LLM/embeddings live inside this function so that unit tests
    injecting fakes never trigger a HuggingFace connection.
    """
    if store is None:
        from keywordsmith.llm import get_embeddings
        from keywordsmith.vectorstore.chroma_store import ChromaKeywordStore

        store = ChromaKeywordStore(embedder=get_embeddings())

    return KeywordNodes(
        seed_fn=seed_fn or generate_seed_keywords,
        expand_fn=expand_fn or expand_keywords,
        score_fn=score_fn or score_keywords,
        seo_fn=seo_fn or generate_seo_metadata,
        advise_fn=advise_fn or generate_recommendations,
        store=store,
    )


def run_workflow(product: ProductInput, nodes: KeywordNodes | None = None) -> SeoResult:
    """Convenience runner: build the graph and execute it for one product."""
    nodes = nodes or default_nodes()
    graph = build_graph(nodes)
    final: KeywordState = graph.invoke({"product": product})
    return SeoResult.build(
        product.name,
        final.get("keywords", []),
        meta_title=final.get("meta_title", ""),
        meta_description=final.get("meta_description", ""),
        recommended_keywords=final.get("recommended_keywords", []),
        suggestions=final.get("suggestions", []),
    )
