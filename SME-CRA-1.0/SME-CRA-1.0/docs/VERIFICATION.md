# Release verification record — SME-CRA-1.0

Prepared: 16 November 2026.

| Check | Result | Evidence / detail |
|---|---|---|
| Python modules compile | PASS | `python -m compileall -q app` |
| Backend unit + API tests | PASS | 9 pytest tests |
| Database initial migration | PASS | Alembic against local SQLite fixture |
| Idempotent demo seeding | PASS | Seed executed twice with no duplicates for the same DB |
| OpenAPI to UI route contract | PASS | 9 React routes / 32 declared OpenAPI operations |
| Frontend TSX/TS syntax parser | PASS | TypeScript parse diagnostics = 0 |
| Scenario calculations | PASS | Five fixed scenarios exercised by pytest |
| CSV/XLSX/PDF report endpoints | PASS | API tests inspect response formats and Excel workbook sheets |
| Docker Compose image build | NOT RUN HERE | Docker executable is not available in the packaging environment |
| Full frontend production build | NOT RUN HERE | npm registry DNS/network not available in the packaging environment |
| Browser end-to-end test | NOT RUN HERE | Requires deployed Compose containers and a browser |
| PostgreSQL live container integration | NOT RUN HERE | Requires Docker; ORM tested with SQLite fixture, Postgres SQLAlchemy configuration provided |

**Required workstation release gate:**

```bash
cp .env.example .env
# edit the password
docker compose up -d --build
bash scripts/check.sh
bash scripts/validate-routes-http.sh
docker compose run --rm --no-deps api pytest -q tests
```

Then validate all navigation links, save an edited questionnaire, create a new SME and risk, run one financial scenario, and download each of PDF/XLSX/CSV. Do not claim those checks have passed until they run in the actual Docker environment.
