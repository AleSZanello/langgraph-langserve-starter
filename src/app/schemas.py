"""Pydantic schemas used as LangServe input/output contracts.

These also drive the auto-generated OpenAPI documentation at /docs.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    """Input to the research agent."""

    topic: str = Field(..., min_length=3, description="Topic to research.")
    max_subquestions: int = Field(
        3, ge=1, le=8, description="Number of sub-questions the planner produces."
    )


class Finding(BaseModel):
    """Single research finding tied to a sub-question."""

    subquestion: str
    answer: str
    sources: list[str] = Field(default_factory=list)


class ResearchReport(BaseModel):
    """Output of the research agent."""

    topic: str
    summary: str
    findings: list[Finding]
    used_search: bool = Field(
        ..., description="Whether the researcher used Tavily web search vs LLM-only knowledge."
    )
