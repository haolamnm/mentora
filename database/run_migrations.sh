#!/usr/bin/env bash
# Apply Mentora migrations in filename order with ON_ERROR_STOP.
# Usage:
#   DATABASE_URL=postgresql://... ./database/run_migrations.sh
#   PGHOST=... PGUSER=... PGPASSWORD=... PGDATABASE=... ./database/run_migrations.sh
set -euo pipefail

MIGRATIONS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/migrations" && pwd)"

if [[ -n "${DATABASE_URL:-}" ]]; then
  PSQL=(psql "$DATABASE_URL" -v ON_ERROR_STOP=1 --no-psqlrc)
else
  PSQL=(psql -v ON_ERROR_STOP=1 --no-psqlrc)
fi

echo "Connecting with ${DATABASE_URL:-default libpq environment} ..."

count=0
for file in "$MIGRATIONS_DIR"/*.sql; do
  [[ -e "$file" ]] || { echo "No migration files found in $MIGRATIONS_DIR" >&2; exit 1; }
  echo "Applying $(basename "$file") ..."
  "${PSQL[@]}" -q -f "$file"
  count=$((count + 1))
done

echo "Applied $count migration file(s) with zero errors."
