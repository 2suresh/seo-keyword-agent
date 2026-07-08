"""Factory for the HuggingFace-hosted chat LLM and embedding models.

Uses the HuggingFace Inference API so no local GPU is required. Generation goes
through ``HuggingFaceEndpoint`` wrapped in ``ChatHuggingFace``; embeddings use
``HuggingFaceEndpointEmbeddings``. A single READ token (``HF_TOKEN``) authorizes
both.
"""

from functools import lru_cache

from langchain_huggingface import (
    ChatHuggingFace,
    HuggingFaceEndpoint,
    HuggingFaceEndpointEmbeddings,
)

from keywordsmith.config import get_settings

HF_TOKEN_HELP = (
    "HF_TOKEN is not set. Create a free READ token at "
    "https://huggingface.co/settings/tokens and add it to your .env file."
)


def has_token() -> bool:
    """True if an HF token is configured."""
    return bool(get_settings().hf_token)


def require_token() -> None:
    """Raise a clear error if no HF token is configured (call-time check)."""
    if not has_token():
        raise RuntimeError(HF_TOKEN_HELP)


@lru_cache
def get_llm() -> ChatHuggingFace:
    """Return a cached chat model backed by the HuggingFace Inference API.

    Construction is intentionally lazy about the token: it builds without a
    network call so that graph/app wiring never fails. Missing credentials are
    reported at invocation time via ``require_token`` / the API error handler.
    """
    s = get_settings()
    endpoint = HuggingFaceEndpoint(
        repo_id=s.llm_model,
        task="text-generation",
        provider=s.hf_provider,
        huggingfacehub_api_token=s.hf_token or None,
        temperature=s.llm_temperature,
        max_new_tokens=s.llm_max_new_tokens,
    )
    return ChatHuggingFace(llm=endpoint)


@lru_cache
def get_embeddings() -> HuggingFaceEndpointEmbeddings:
    """Return a cached embedding model backed by the HuggingFace Inference API."""
    s = get_settings()
    return HuggingFaceEndpointEmbeddings(
        model=s.embedding_model,
        huggingfacehub_api_token=s.hf_token or None,
    )
