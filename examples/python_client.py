"""Minimal LangServe Python client showing thread_id resume.

Usage:
    python examples/python_client.py "Building production agents"
"""

from __future__ import annotations

import sys
from uuid import uuid4

import httpx

HOST = "http://localhost:8000"


def main() -> None:
    topic = sys.argv[1] if len(sys.argv) > 1 else "Agentic AI Engineering"
    thread_id = str(uuid4())

    payload = {
        "input": {"topic": topic, "max_subquestions": 3},
        "config": {"configurable": {"thread_id": thread_id}},
    }
    r = httpx.post(f"{HOST}/research/invoke", json=payload, timeout=120)
    r.raise_for_status()
    output = r.json().get("output", r.json())

    print(f"Topic:        {output['topic']}")
    print(f"Thread ID:    {thread_id}")
    print(f"Used search:  {output['used_search']}")
    print()
    print("Summary:")
    print(output["summary"])
    print()
    print(f"Findings ({len(output['findings'])}):")
    for i, f in enumerate(output["findings"], start=1):
        print(f"  {i}. {f['subquestion']}")
        print(f"     {f['answer']}")


if __name__ == "__main__":
    main()
