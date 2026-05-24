"""Smoke test: graph compiles and runs end-to-end with the FakeListLLM fallback."""

from __future__ import annotations

import os

import pytest
from langgraph.checkpoint.memory import MemorySaver


@pytest.fixture(autouse=True)
def _force_fake_llm(monkeypatch):
    monkeypatch.setenv("FAKE_LLM", "1")
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("TAVILY_API_KEY", raising=False)
    # bust cached settings
    from app import config as cfg

    cfg.get_settings.cache_clear()


def test_graph_compiles_and_runs():
    from app.graph.builder import build_graph

    graph = build_graph(checkpointer=MemorySaver())
    config = {"configurable": {"thread_id": "test-thread"}}

    result = graph.invoke({"topic": "LangGraph", "max_subquestions": 3}, config=config)

    assert result["topic"] == "LangGraph"
    assert "subquestions" in result and len(result["subquestions"]) > 0
    assert "findings" in result and len(result["findings"]) > 0
    assert "summary" in result and isinstance(result["summary"], str)
    assert result.get("used_search") is False


def test_thread_resume_persists_state():
    """Same thread_id sees prior state via the checkpointer."""
    from app.graph.builder import build_graph

    saver = MemorySaver()
    graph = build_graph(checkpointer=saver)
    config = {"configurable": {"thread_id": "resume-test"}}

    graph.invoke({"topic": "MCP", "max_subquestions": 2}, config=config)

    # The checkpointer should have a stored state for this thread
    state = graph.get_state(config)
    assert state is not None
    assert state.values.get("topic") == "MCP"
