#!/usr/bin/env bash
# Single-shot research request. Pass the topic as $1.
# Usage:  bash examples/curl_invoke.sh "What is LangGraph?"
set -euo pipefail
TOPIC="${1:-What is LangGraph?}"
HOST="${HOST:-http://localhost:8000}"

curl -sS -X POST "$HOST/research/invoke" \
  -H "content-type: application/json" \
  -d "$(cat <<EOF
{
  "input": {"topic": "$TOPIC", "max_subquestions": 3},
  "config": {"configurable": {"thread_id": "demo-thread-001"}}
}
EOF
)" | jq .
