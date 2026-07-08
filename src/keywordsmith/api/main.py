"""FastAPI application entrypoint."""

from __future__ import annotations

import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from keywordsmith import __version__
from keywordsmith.api.routes import router
from keywordsmith.config import get_settings

WEB_DIR = Path(__file__).resolve().parent.parent / "web"


def create_app() -> FastAPI:
    """Application factory."""
    logging.basicConfig(
        level=get_settings().log_level.upper(),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    app = FastAPI(
        title="keywordsmith",
        version=__version__,
        description="SEO keyword finder from product information "
        "(LangGraph + LangChain + Chroma, powered by the HuggingFace Inference API).",
    )

    # Permissive CORS for local dev / separate front-ends.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(router)

    # Serve the browser UI at "/" and its assets under /static.
    index_file = WEB_DIR / "index.html"
    if index_file.exists():
        app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")

    @app.get("/", include_in_schema=False)
    def index():
        if index_file.exists():
            return FileResponse(str(index_file))
        # Clear message instead of a bare 404 if the UI assets are missing.
        return JSONResponse(
            status_code=500,
            content={
                "detail": (
                    "UI not found at "
                    f"{index_file}. You may be running an older build without the "
                    "web/ folder. Update the code (ensure src/keywordsmith/web/"
                    "index.html exists) and restart the server. The API still works "
                    "at POST /keywords and GET /docs."
                )
            },
        )

    return app


app = create_app()


def run() -> None:
    """Console-script entrypoint (``keywordsmith``)."""
    import uvicorn

    s = get_settings()
    uvicorn.run(
        "keywordsmith.api.main:app",
        host=s.api_host,
        port=s.api_port,
        log_level=s.log_level,
    )


if __name__ == "__main__":
    run()
