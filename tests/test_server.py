"""Smoke test: FastAPI app boots and exposes the expected LangServe routes."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def _force_fake_llm(monkeypatch):
    monkeypatch.setenv("FAKE_LLM", "1")
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    from app import config as cfg

    cfg.get_settings.cache_clear()


@pytest.fixture
def client() -> TestClient:
    from app.server import create_app

    return TestClient(create_app())


def test_health_endpoint(client: TestClient):
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["llm_provider"] == "fake"


def test_langserve_routes_registered(client: TestClient):
    """Verify LangServe added the expected routes under /research.

    We don't hit /research/invoke directly because the LangServe ↔ LangGraph
    checkpointer integration is finicky in TestClient; end-to-end graph
    execution is already covered by test_graph.py. This test confirms the
    server is correctly wired.
    """
    routes = {route.path for route in client.app.routes}
    expected = {
        "/research/invoke",
        "/research/batch",
        "/research/stream",
        "/research/stream_events",
        "/research/input_schema",
        "/research/output_schema",
        "/research/config_schema",
    }
    missing = expected - routes
    assert not missing, f"missing LangServe routes: {missing}"


def test_openapi_schema_includes_research(client: TestClient):
    r = client.get("/openapi.json")
    assert r.status_code == 200
    spec = r.json()
    paths = set(spec.get("paths", {}).keys())
    assert "/research/invoke" in paths
    assert "/health" in paths
