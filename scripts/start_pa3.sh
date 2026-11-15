#!/usr/bin/env bash
# Start the dedicated local PostgreSQL + Python + Bun rehearsal.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
for tool in bun uv docker; do command -v "$tool" >/dev/null || { echo "Missing required tool: $tool"; exit 1; }; done
if docker container inspect mentora-pa3-db >/dev/null 2>&1; then
  docker start mentora-pa3-db >/dev/null
else
  docker run -d --name mentora-pa3-db -e POSTGRES_HOST_AUTH_METHOD=trust -e POSTGRES_DB=mentora -p 127.0.0.1:55439:5432 -v mentora-pa3-data:/var/lib/postgresql/data postgres:17-alpine >/dev/null
fi
for attempt in $(seq 1 30); do
  if docker exec mentora-pa3-db pg_isready -U postgres -d mentora >/dev/null; then break; fi
  if [ "$attempt" -eq 30 ]; then echo "Database did not become ready"; exit 1; fi
  sleep 1
done
uv sync --project backend --frozen
(cd frontend && bun install --frozen-lockfile && bun run build)
DATABASE_URL=postgresql://postgres@127.0.0.1:55439/mentora MENTORA_DEMO_AUTH=1 uv run --project backend uvicorn mentora.main:app --app-dir backend --host 127.0.0.1 --port 8039 &
API_PID=$!
cleanup() { kill "$API_PID" 2>/dev/null || true; }
trap cleanup EXIT INT TERM
for attempt in $(seq 1 30); do
  if curl --fail --silent http://127.0.0.1:8039/api/health >/dev/null; then break; fi
  if ! kill -0 "$API_PID" 2>/dev/null; then echo "API failed; check port 8039"; exit 1; fi
  sleep 1
done
echo "Open http://127.0.0.1:3039/booking"
(cd frontend && bun run start)
