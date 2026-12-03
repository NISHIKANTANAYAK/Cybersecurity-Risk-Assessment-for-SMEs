#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo 'DANGER: this removes the entire project PostgreSQL volume, including user-created data.'
echo 'Run scripts/backup-db.sh before continuing.'
printf 'Type DELETE-SME-CRA to destroy and regenerate the demo database: '
read -r confirm
if [[ "$confirm" != DELETE-SME-CRA ]]; then echo 'Cancelled'; exit 1; fi
docker compose down -v
docker compose up -d --build
echo 'Seed will run automatically at API startup. Run scripts/check.sh.'
