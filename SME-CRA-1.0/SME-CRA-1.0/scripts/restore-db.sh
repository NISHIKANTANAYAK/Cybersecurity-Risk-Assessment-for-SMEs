#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -ne 1 || ! -s "$1" ]]; then echo 'Usage: scripts/restore-db.sh backups/your-file.dump' >&2; exit 2; fi
printf 'WARNING: restore replaces/conflicts with current schema. Restore only to a stopped/test environment. Type RESTORE to continue: '
read -r confirm
if [[ "$confirm" != RESTORE ]]; then echo 'Cancelled'; exit 1; fi
docker compose stop api frontend
docker compose exec -T db sh -c 'PGPASSWORD="$POSTGRES_PASSWORD" pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists --no-owner --no-privileges' < "$1"
docker compose up -d api frontend
echo 'Restore completed; verify with scripts/check.sh'
