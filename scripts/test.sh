#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if command -v docker >/dev/null 2>&1; then
    docker compose run --rm --no-deps api pytest -q tests
else
    cd backend && python -m pytest -q tests
fi
