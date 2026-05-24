"""Graph state — TypedDict with reducers.

Mirrors the Cert_3 LangGraph pattern: TypedDict + Annotated[list, operator.add]
so worker nodes can append findings without mutating shared state.
"""

from __future__ import annotations

import operator
from typing import Annotated, TypedDict


class Finding(TypedDict):
    subquestion: str
    answer: str
    sources: list[str]


class ResearchState(TypedDict, total=False):
    # inputs
    topic: str
    max_subquestions: int

    # planner output
    subquestions: list[str]

    # researcher accumulates findings via operator.add reducer
    findings: Annotated[list[Finding], operator.add]

    # synthesizer output
    summary: str
    used_search: bool
