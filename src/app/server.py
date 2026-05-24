"""FastAPI app exposing the LangGraph research agent via LangServe.

Auto-generated endpoints (under /research):
    POST /research/invoke        single-shot
    POST /research/batch         parallel batch
    POST /research/stream        SSE token/event stream
    POST /research/stream_events streaming with intermediate node events
    GET  /research/playground    interactive UI
    GET  /docs                   OpenAPI / Swagger
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from langserve import add_routes

from app.config import get_settings
from app.graph.builder import build_graph
from app.observability.langfuse_setup import get_langfuse_callbacks
from app.schemas import ResearchReport, ResearchRequest


def create_app() -> FastAPI:
    """Application factory — keeps testability clean."""
    settings = get_settings()
    app = FastAPI(
        title="langgraph-langserve-starter",
        version="0.1.0",
        description="Research agent built with LangGraph, served via LangServe.",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    graph = build_graph()
    callbacks = get_langfuse_callbacks()
    runnable = graph.with_config({"callbacks": callbacks}) if callbacks else graph

    add_routes(
        app,
        runnable,
        path="/research",
        input_type=ResearchRequest,
        output_type=ResearchReport,
        config_keys=["configurable"],  # exposes thread_id
    )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {
            "status": "ok",
            "llm_provider": settings.llm_provider,
            "langfuse": "on" if settings.langfuse_enabled else "off",
        }

    return app


app = create_app()
