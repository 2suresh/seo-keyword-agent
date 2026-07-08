"""Pydantic models for input products and keyword output."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class KeywordType(str, Enum):
    """Short-head vs. long-tail classification."""

    SHORT = "short"
    LONG_TAIL = "long_tail"


class ProductInput(BaseModel):
    """Product information supplied by the caller."""

    name: str = Field(..., description="Product name", min_length=1)
    purpose: str = Field(..., description="What the product is for / the problem it solves")
    ingredients: list[str] = Field(
        default_factory=list,
        description="Key ingredients, materials, or components",
    )
    category: str | None = Field(None, description="Product category, e.g. 'skincare'")
    target_audience: str | None = Field(
        None, description="Who the product is for, e.g. 'new parents'"
    )
    description: str | None = Field(None, description="Free-form marketing description")

    def to_context(self) -> str:
        """Flatten the product into a text block for prompting."""
        parts = [f"Name: {self.name}", f"Purpose: {self.purpose}"]
        if self.category:
            parts.append(f"Category: {self.category}")
        if self.target_audience:
            parts.append(f"Target audience: {self.target_audience}")
        if self.ingredients:
            parts.append("Ingredients/components: " + ", ".join(self.ingredients))
        if self.description:
            parts.append(f"Description: {self.description}")
        return "\n".join(parts)


class Keyword(BaseModel):
    """A single ranked keyword."""

    term: str = Field(..., description="The keyword phrase")
    type: KeywordType = Field(..., description="short or long_tail")
    score: float = Field(..., ge=0.0, le=1.0, description="Relevance score 0-1")
    rationale: str = Field("", description="Why this keyword is relevant")


class KeywordResult(BaseModel):
    """Keyword-only response (kept for backward compatibility)."""

    product: str = Field(..., description="Product name echoed back")
    keywords: list[Keyword] = Field(default_factory=list)
    count: int = Field(0, description="Number of keywords returned")

    @classmethod
    def build(cls, product_name: str, keywords: list[Keyword]) -> KeywordResult:
        return cls(product=product_name, keywords=keywords, count=len(keywords))


class SeoResult(BaseModel):
    """Full SEO response: ranked keywords plus generated meta title/description."""

    product: str = Field(..., description="Product name echoed back")
    meta_title: str = Field("", description="SEO-optimized <title> (~60 chars)")
    meta_description: str = Field("", description="SEO meta description (~155 chars)")
    keywords: list[Keyword] = Field(default_factory=list)
    recommended_keywords: list[str] = Field(
        default_factory=list, description="Primary keywords to prioritize first"
    )
    suggestions: list[str] = Field(
        default_factory=list, description="Actionable SEO suggestions / tips"
    )
    count: int = Field(0, description="Number of keywords returned")

    @classmethod
    def build(
        cls,
        product_name: str,
        keywords: list[Keyword],
        meta_title: str = "",
        meta_description: str = "",
        recommended_keywords: list[str] | None = None,
        suggestions: list[str] | None = None,
    ) -> SeoResult:
        return cls(
            product=product_name,
            meta_title=meta_title,
            meta_description=meta_description,
            keywords=keywords,
            recommended_keywords=recommended_keywords or [],
            suggestions=suggestions or [],
            count=len(keywords),
        )
