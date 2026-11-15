#!/usr/bin/env bash
# Local rehearsal only. Dedicated DB/volume; never stops other projects' services.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
for tool in bun uv docker; do
  command -v "$tool" >/dev/null || { echo "Missing required tool: $tool"; exit 1; }
done
for port in 8039 3039; do
  if lsof -nP -iTCP:"$port" -sTCP:LISTEN >/dev/null 2>&1; then
    echo "Port $port is already in use. Stop your existing Mentora rehearsal first."
    exit 1
  fi
done
docker compose -p mentora-sprint4 -f compose.sprint4.yaml up -d --wait db
uv sync --project backend --frozen
(cd ui-prototype && bun install --frozen-lockfile && bun run build)
export DATABASE_URL="postgresql://postgres@127.0.0.1:55440/mentora_s4"
export MENTORA_DEMO_AUTH=1
# Optional project-only configuration; exported values take precedence.
# A generic inherited GEMINI_API_KEY never enables the application provider.
AI_ENV_ARGS=()
if [ -f backend/.env ]; then AI_ENV_ARGS=(--env-file backend/.env); fi
uv run --project backend uvicorn app:app --app-dir backend --host 127.0.0.1 --port 8039 "${AI_ENV_ARGS[@]}" &
API_PID=$!
cleanup() { kill "$API_PID" 2>/dev/null || true; }
trap cleanup EXIT INT TERM
for attempt in $(seq 1 30); do
  if curl --fail --silent http://127.0.0.1:8039/api/health >/dev/null; then break; fi
  if ! kill -0 "$API_PID" 2>/dev/null; then echo "API failed to start"; exit 1; fi
  if [ "$attempt" -eq 30 ]; then echo "API readiness timed out"; exit 1; fi
  sleep 1
done
echo "Open http://127.0.0.1:3039/learn (local demo accounts, persistent database)"
(cd ui-prototype && bun run start)
