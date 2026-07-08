"""Run the keyword workflow directly (no API server) against a product.

Requires a HuggingFace token in your .env (HF_TOKEN). Models run on the hosted
HuggingFace Inference API, so no local GPU is needed.

Usage:
    python examples/run_local.py
"""

from __future__ import annotations

import json
from pathlib import Path

from keywordsmith.graph.workflow import run_workflow
from keywordsmith.schemas import ProductInput


def main() -> None:
    data = json.loads((Path(__file__).parent / "sample_request.json").read_text())
    product = ProductInput(**data)
    result = run_workflow(product)
    print(json.dumps(result.model_dump(), indent=2))


if __name__ == "__main__":
    main()
