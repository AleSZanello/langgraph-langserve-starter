"""Graph builder — wires nodes + edges + checkpointer.

The compiled graph is what LangServe wraps as REST endpoints. Calling
`build_graph()` is idempotent; the SqliteSaver persists across processes.
"""

from __future__ import annotations

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph

from app.config import get_settings
from app.graph.nodes import planner_node, researcher_node, synthesizer_node
from app.graph.router import after_researcher
from app.graph.state import ResearchState


def build_graph(checkpointer: SqliteSaver | None = None):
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
        checkpointer = SqliteSaver.from_conn_string(settings.checkpoint_db_path)

    return graph.compile(checkpointer=checkpointer)
