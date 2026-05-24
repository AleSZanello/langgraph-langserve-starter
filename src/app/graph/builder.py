"""Graph builder — wires nodes + edges + checkpointer.

The compiled graph is what LangServe wraps as REST endpoints. Calling
`build_graph()` is idempotent; the SqliteSaver persists across processes.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph

from app.config import get_settings
from app.graph.nodes import planner_node, researcher_node, synthesizer_node
from app.graph.router import after_researcher
from app.graph.state import ResearchState


def _open_sqlite_saver(db_path: str) -> SqliteSaver:
    """Open a SqliteSaver against `db_path`. Connection lives for the process.

    `SqliteSaver.from_conn_string()` returns a context manager in current
    langgraph versions, which is awkward when the graph outlives a `with`
    block. Constructing directly with a sqlite3 connection sidesteps that.
    """
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    return SqliteSaver(conn)


def build_graph(checkpointer: BaseCheckpointSaver[Any] | None = None):
    """Build and compile the research graph.

    Args:
        checkpointer: Optional override (mainly for tests). When None, a
            SqliteSaver is created from `Settings.checkpoint_db_path`.

    Returns:
        Compiled LangGraph runnable, ready for `.invoke()`, `.stream()`, or
        LangServe `add_routes()`.
    """
    settings = get_settings()

    graph = StateGraph(ResearchState)
    graph.add_node("planner", planner_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("synthesizer", synthesizer_node)

    graph.add_edge(START, "planner")
    graph.add_edge("planner", "researcher")
    graph.add_conditional_edges(
        "researcher", after_researcher, {"synthesizer": "synthesizer", "__end__": END}
    )
    graph.add_edge("synthesizer", END)

    if checkpointer is None:
        checkpointer = _open_sqlite_saver(settings.checkpoint_db_path)

    return graph.compile(checkpointer=checkpointer)
