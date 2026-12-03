#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ ! -f .env ]]; then cp .env.example .env; echo 'Created .env from example. Change POSTGRES_PASSWORD before use.'; fi
docker compose up -d --build
echo 'Web: http://localhost:3200 (or WEB_PORT in .env)'
echo 'API docs: http://localhost:8200/docs (or API_PORT in .env)'
echo 'Check: docker compose ps'
