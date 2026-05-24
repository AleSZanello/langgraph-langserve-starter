#!/usr/bin/env bash
# Stream node-level events (SSE).
# Usage:  bash examples/curl_stream.sh "Spec-Driven Development"
set -euo pipefail
TOPIC="${1:-Spec-Driven Development}"
HOST="${HOST:-http://localhost:8000}"

curl -N -X POST "$HOST/research/stream_events" \
  -H "content-type: application/json" \
  -d "$(cat <<EOF
{
  "input": {"topic": "$TOPIC", "max_subquestions": 3},
  "config": {"configurable": {"thread_id": "stream-demo"}}
}
EOF
)"
