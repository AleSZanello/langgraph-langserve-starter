# langgraph-langserve-starter

> Production-grade REST API template exposing a LangGraph agent via LangServe — checkpointing, streaming, and observability included.

The smallest possible footprint that shows the seam between **LangGraph** and **LangServe** correctly — including the thread-resume pattern over HTTP.

## Why this exists

Most LangGraph tutorials live in notebooks. Most LangServe examples wrap simple chains, not state machines. This repo fills the gap: a real `StateGraph` (supervisor → workers → synthesizer) exposed at `/research/invoke`, `/research/stream`, `/research/playground` — with `SqliteSaver` checkpoints persisting across requests via `thread_id`.

## Architecture

```mermaid
flowchart LR
  C[Client] -->|POST /research/invoke| F[FastAPI]
  F --> LS[LangServe add_routes]
  LS --> G((Compiled Graph))
  G -->|planner| N1[Plan sub-questions]
  N1 -->|researcher| N2[Answer each]
  N2 -->|synthesizer| N3[ResearchReport]
  G -.checkpoints.-> S[(SQLite)]
```

## Quickstart

```bash
git clone https://github.com/AleSZanello/langgraph-langserve-starter
cd langgraph-langserve-starter
cp .env.example .env                      # optionally add GOOGLE_API_KEY / TAVILY_API_KEY
pip install -e .
uvicorn app.server:app --reload
```

Then open <http://localhost:8000/research/playground> or:

```bash
bash examples/curl_invoke.sh "What is LangGraph?"
```

> **Zero-key mode:** if `GOOGLE_API_KEY` is unset, the server boots in `FAKE_LLM=1` mode and returns canned responses — perfect for exploring the API surface without provider setup.

## Endpoints

| Path | Method | Purpose |
|---|---|---|
| `/research/invoke` | POST | Single-shot research |
| `/research/stream` | POST | Token + node-event streaming |
| `/research/batch` | POST | Parallel batch invocations |
| `/research/playground` | GET | LangServe interactive UI |
| `/health` | GET | Liveness |
| `/docs` | GET | OpenAPI / Swagger |

## Checkpointing & resuming threads

Pass a `thread_id` in the LangServe config to resume an interrupted research session:

```bash
curl -X POST http://localhost:8000/research/invoke \
  -H "content-type: application/json" \
  -d '{"input":{"topic":"Multi-agent eval strategies"},"config":{"configurable":{"thread_id":"abc-123"}}}'
```

State persists in `./checkpoints.sqlite` (override via `CHECKPOINT_DB_PATH`).

## Observability (optional)

Set `LANGFUSE_PUBLIC_KEY` + `LANGFUSE_SECRET_KEY` in `.env` to enable trace export. The callback handler is mounted on the FastAPI app, so every invoke/stream produces a trace.

## Swap the LLM

Edit `src/app/graph/nodes.py` — `get_llm()` is a one-line switch. Provider matrix:

| Env | Provider |
|---|---|
| `GOOGLE_API_KEY` (default) | `ChatGoogleGenerativeAI` (Gemini 2.0 Flash) |
| `OPENAI_API_KEY` | `ChatOpenAI` |
| `ANTHROPIC_API_KEY` | `ChatAnthropic` |
| _(none)_ | `FakeListLLM` (canned) |

## Extending the graph

Add a node in `src/app/graph/nodes.py`, register it in `src/app/graph/builder.py`, wire edges in `src/app/graph/router.py`. State is a `TypedDict` in `state.py` — reducers use `Annotated[list, operator.add]` for accumulation.

## Run tests

```bash
pip install -e ".[dev]"
pytest
```

Tests use `FakeListLLM` and FastAPI's `TestClient` — no network, no keys.

## License

MIT — see [LICENSE](./LICENSE).

---

Built by [Ale Zanello](https://azanello.com) — Agentic AI & GenAI Engineer.
Part of [`labs/`](https://azanello.com) experiments in agentic AI.
