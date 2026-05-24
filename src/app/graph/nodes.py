"""Graph nodes — planner, researcher, synthesizer.

Each node is a pure function `(state) -> partial_state`. LLM choice is centralized
in `get_llm()` so swapping providers is one line.
"""

from __future__ import annotations

import json
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from app.config import get_settings
from app.graph.state import Finding, ResearchState
from app.tools.search import maybe_search


def get_llm() -> BaseChatModel:
    """Return a BaseChatModel based on which provider key is configured."""
    settings = get_settings()
    provider = settings.llm_provider

    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.2)

    if provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(model="gpt-4o-mini", temperature=0.2)

    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(model="claude-3-5-haiku-latest", temperature=0.2)

    # fallback
    from langchain_core.language_models.fake_chat_models import FakeListChatModel

    return FakeListChatModel(
        responses=[
            json.dumps(
                {
                    "subquestions": [
                        "What problem does this topic solve?",
                        "What are the key concepts?",
                        "What are real-world use cases?",
                    ]
                }
            ),
            "It addresses an interesting problem in the domain.",
            "The key concepts include components A, B, and C.",
            "Common use cases include scenarios X, Y, and Z.",
            "This topic represents a meaningful area with multiple facets.",
        ]
    )


def planner_node(state: ResearchState) -> dict[str, Any]:
    """Plan sub-questions from the topic."""
    llm = get_llm()
    topic = state["topic"]
    n = state.get("max_subquestions", 3)

    system = SystemMessage(
        content=(
            "You are a research planner. Decompose the user's topic into "
            f"exactly {n} concrete, non-overlapping sub-questions. "
            'Return JSON only, shape: {"subquestions": ["q1", "q2", ...]}.'
        )
    )
    user = HumanMessage(content=f"Topic: {topic}")
    raw = llm.invoke([system, user])

    try:
        data = json.loads(_extract_text(raw))
        subqs = list(data.get("subquestions", []))[:n]
    except (json.JSONDecodeError, ValueError, TypeError):
        # fallback if the LLM returns prose
        subqs = [f"What about {topic} from angle {i + 1}?" for i in range(n)]

    return {"subquestions": subqs}


def researcher_node(state: ResearchState) -> dict[str, Any]:
    """Answer each sub-question — uses Tavily if available, else LLM-only.

    Returns a partial state with one Finding per sub-question; the reducer in
    `state.findings` (operator.add) concatenates across runs.
    """
    llm = get_llm()
    findings: list[Finding] = []
    used_search = False

    for subq in state.get("subquestions", []):
        sources = maybe_search(subq)
        if sources:
            used_search = True
            context = "\n".join(f"- {s}" for s in sources)
            prompt = (
                f"Question: {subq}\n\nSources:\n{context}\n\n"
                "Write a concise answer grounded in the sources above."
            )
        else:
            prompt = f"Question: {subq}\n\nGive a concise, accurate answer from general knowledge."

        ans = _extract_text(llm.invoke([HumanMessage(content=prompt)]))
        findings.append({"subquestion": subq, "answer": ans, "sources": sources})

    return {"findings": findings, "used_search": used_search}


def synthesizer_node(state: ResearchState) -> dict[str, Any]:
    """Aggregate findings into a single summary."""
    llm = get_llm()
    findings = state.get("findings", [])
    if not findings:
        return {"summary": "No findings to synthesize."}

    bullets = "\n".join(f"- {f['subquestion']}: {f['answer']}" for f in findings)
    prompt = (
        f"Topic: {state['topic']}\n\nFindings:\n{bullets}\n\n"
        "Write a 3-4 sentence executive summary."
    )
    summary = _extract_text(llm.invoke([HumanMessage(content=prompt)]))
    return {"summary": summary}


def _extract_text(message: Any) -> str:
    """Extract plain-text content from a BaseChatModel response."""
    content = getattr(message, "content", message)
    if isinstance(content, list):
        # Anthropic returns list-of-blocks; join text blocks.
        return "".join(
            block.get("text", "") if isinstance(block, dict) else str(block) for block in content
        )
    return str(content)
