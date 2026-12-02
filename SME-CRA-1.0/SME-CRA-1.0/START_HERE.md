# START HERE — SME-CRA-1.0

## Docker Compose quick start

```bash
cd SME-CRA-1.0
cp .env.example .env
# set POSTGRES_PASSWORD to a unique URL-safe password
bash scripts/start.sh
```

- Web: `http://localhost:3200`
- API documentation: `http://localhost:8200/docs`
- Health: `http://localhost:8200/api/v1/health`

## What to demonstrate

1. Executive dashboard — seeded cyber risk across 30 **synthetic** SMEs.
2. Research evidence — real official incident statistics, Indian SME study and a documented case.
3. Risk questionnaire — 36 questions across six NIST functions.
4. Risk register — 5×5 heatmap, inherent risk and projected residual risk.
5. Mitigation planner — adjust annual security budget and choose proposed controls.
6. Scenario laboratory — test five hypothetical cyber scenarios.
7. Reports — export the selected assessment as PDF / Excel / CSV.

## API/frontend mapping

`docs/ROUTE_MATRIX.md` is the authoritative integration map. Run `bash scripts/validate-routes-http.sh` after startup (or developer-only `python3 scripts/validate-routes.py`) to verify each declared UI route has real FastAPI operations.

## Verification

```bash
bash scripts/check.sh
# containerized pytest:
docker compose run --rm --no-deps api pytest -q tests
```

**Read `README.md` for installation, architecture, calculation definitions, source links, known limitations, safe backup/restore and troubleshooting.**
