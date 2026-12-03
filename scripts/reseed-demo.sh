#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo 'Idempotent seed: restores missing demo records; preserves user-entered and edited data.'
docker compose exec api python -m app.seed
