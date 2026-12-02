#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; source .env; set +a
curl -fsS "http://localhost:${API_PORT:-8200}/api/v1/health"
echo
curl -fsS "http://localhost:${API_PORT:-8200}/api/v1/questionnaire" | python3 -c 'import json,sys; x=json.load(sys.stdin); assert len(x["questions"])==36;print("36 questionnaire items PASS")'
curl -fsS "http://localhost:${API_PORT:-8200}/api/v1/organizations" | python3 -c 'import json,sys; x=json.load(sys.stdin);print(f"{len(x)} organization records")'
curl -fsS "http://localhost:${API_PORT:-8200}/api/v1/risks" | python3 -c 'import json,sys; x=json.load(sys.stdin);print(f"{len(x)} risk records")'
