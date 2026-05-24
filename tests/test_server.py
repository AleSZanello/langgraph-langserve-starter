"""Smoke test: FastAPI app boots, /health responds, /research/invoke roundtrips."""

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


def test_invoke_endpoint(client: TestClient):
    r = client.post(
        "/research/invoke",
        json={
            "input": {"topic": "LangServe", "max_subquestions": 2},
            "config": {"configurable": {"thread_id": "smoke-1"}},
        },
    )
    assert r.status_code == 200, r.text
    body = r.json()
    # LangServe wraps output under "output"
    output = body.get("output", body)
    assert output["topic"] == "LangServe"
    assert isinstance(output.get("findings"), list)
