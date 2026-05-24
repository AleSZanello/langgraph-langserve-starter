"""Conditional edge logic — when to stop researching, when to synthesize."""

from __future__ import annotations

from app.graph.state import ResearchState


def after_researcher(state: ResearchState) -> str:
    """Decide whether to synthesize or finish.

    If at least one finding exists, go to synthesizer; otherwise end early.
    """
    if state.get("findings"):
        return "synthesizer"
    return "__end__"
