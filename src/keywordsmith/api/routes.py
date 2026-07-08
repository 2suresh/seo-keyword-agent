"""API routes."""

from __future__ import annotations

import json
import logging

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool

from keywordsmith.api.deps import get_graph
from keywordsmith.graph.state import KeywordState
from keywordsmith.llm import HF_TOKEN_HELP, has_token
from keywordsmith.schemas import ProductInput, SeoResult

logger = logging.getLogger("keywordsmith.api")
router = APIRouter()

_MAX_UPLOAD_BYTES = 1_000_000  # 1 MB cap for prefill uploads
_STR_FIELDS = {"name", "purpose", "category", "target_audience", "description"}


@router.get("/health", tags=["system"])
def health() -> dict:
    """Liveness probe."""
    return {"status": "ok", "hf_token_configured": has_token()}


@router.post("/keywords", response_model=SeoResult, tags=["keywords"])
async def generate_keywords(product: ProductInput, graph=Depends(get_graph)) -> SeoResult:
    """Generate ranked SEO keywords + meta title/description from product info."""
    if not has_token():
        raise HTTPException(status_code=503, detail=HF_TOKEN_HELP)

    logger.info("Generating SEO for product: %s", product.name)
    try:
        # The graph is synchronous and I/O-bound (LLM calls); run it off the
        # event loop so the server can handle other requests concurrently.
        final: KeywordState = await run_in_threadpool(graph.invoke, {"product": product})
    except Exception as exc:  # noqa: BLE001
        logger.exception("Keyword generation failed")
        raise HTTPException(
            status_code=502,
            detail=f"Keyword generation failed (check HuggingFace token / model access): {exc}",
        ) from exc

    return SeoResult.build(
        product.name,
        final.get("keywords", []),
        meta_title=final.get("meta_title", ""),
        meta_description=final.get("meta_description", ""),
        recommended_keywords=final.get("recommended_keywords", []),
        suggestions=final.get("suggestions", []),
    )


@router.post("/upload", tags=["keywords"])
async def upload_product(file: UploadFile = File(...)) -> dict:
    """Parse an uploaded .json or .txt/.md file into product fields for prefill.

    JSON is mapped onto the product schema; plain text becomes the description
    (with the filename used as a fallback product name). Returns a partial field
    map — the client fills the form and the user can edit before generating.
    """
    raw = await file.read()
    if len(raw) > _MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File too large (max 1 MB).")

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=400, detail="File must be UTF-8 text.") from exc

    filename = (file.filename or "").lower()
    fields: dict = {}

    if filename.endswith(".json"):
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise HTTPException(status_code=400, detail=f"Invalid JSON: {exc}") from exc
        if not isinstance(data, dict):
            raise HTTPException(status_code=400, detail="JSON must be an object.")
        for key in _STR_FIELDS:
            if isinstance(data.get(key), str):
                fields[key] = data[key]
        ingredients = data.get("ingredients")
        if isinstance(ingredients, list):
            fields["ingredients"] = [str(i) for i in ingredients if str(i).strip()]
    else:
        # Plain text / markdown -> description.
        fields["description"] = text.strip()
        stem = filename.rsplit("/", 1)[-1].rsplit(".", 1)[0]
        if stem:
            fields.setdefault("name", stem.replace("_", " ").replace("-", " ").title())

    return {"fields": fields}
