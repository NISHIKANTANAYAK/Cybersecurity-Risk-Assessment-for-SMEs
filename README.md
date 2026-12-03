<<<<<<< HEAD
# SME-CRA 1.0 — Cybersecurity Risk Assessment for SMEs

**PGDM research + working React / Python analytics prototype**  
**Release:** `SME-CRA-1.0` | **Prepared:** 16 November 2026 | **Status:** Local-first demo, not production-ready

SME Cyber Risk Analytics (SME-CRA) is an applied cybersecurity risk assessment and management-decision prototype for small and medium enterprises. It demonstrates a 36-item security questionnaire, project-defined maturity and risk scoring, documented public research findings, business-impact simulations, control prioritization under an annual budget, and PDF/Excel/CSV assessment reports.

> **Research integrity:** The 30 sample SMEs and their 180 risk observations are synthetic examples. The published survey/government statistics are in separate tables with source URLs. Scenario probabilities, control prices and loss figures are illustrative assumptions rather than real cyber incident probability estimates. Neither the score nor the app constitutes a security certification, regulatory compliance opinion, or penetration test.

## 1. Deliverables in this ZIP

- `compose.yaml` — PostgreSQL, FastAPI, and React/Nginx services in one Docker Compose stack.
- `backend/` — Python FastAPI backend, SQLAlchemy models, Alembic initial migration, risk/maturity/financial scoring, curated source data, deterministic seed, unit/API tests, report exporters.
- `frontend/` — React + TypeScript + Vite UI, Nginx API reverse proxy, nine functional pages, live API integration, interactive graphs, forms and report downloads.
- `docs/ROUTE_MATRIX.md` — frontend-to-backend route contract and request flow.
- `docs/route-contract.json` — machine-verifiable route/interface inventory.
- `docs/ARCHITECTURE.md` — component diagram, networks, provenance and security boundaries.
- `docs/RESEARCH_METHOD.md` — published research references, provenance, mathematical calculations and limitations.
- `docs/DATA_DICTIONARY.md`, `docs/QUESTIONNAIRE.md`, `docs/openapi.json`, `docs/VERIFICATION.md` — schema, questionnaire, API snapshot and test status.
- `docs/DEMO_SCRIPT.md` — walkthrough and expected outputs for the PGDM viva.
- `scripts/` — start, health/seed checks, tests, backup, restore, safe reset and route validation.

## 2. Prerequisites

- Docker Engine 24+ and Docker Compose V2 (Ubuntu/macOS/Windows Docker Desktop).
- Minimum **4 GB RAM** allocated to Docker recommended for local builds.
- Free local ports **3200** (web), **8200** (direct API) and **55433** (PostgreSQL inspection). These are configurable.
- Internet access when building containers the first time to pull base images and fetch pip/npm dependencies.
- No paid API keys, cloud account, commercial SIEM or external cyberattack services.

**Ubuntu:** Install Docker Engine and its Compose plugin from official Docker instructions, and ensure the Docker daemon works using `docker info`.

## 3. Installation

Extract the archive into the intended project directory, then:

```bash
cd SME-CRA-1.0
cp .env.example .env
# Edit .env and change POSTGRES_PASSWORD; use URL-safe characters for local development.

docker compose up -d --build
# OR
bash scripts/start.sh
```

The API starts after the database passes its health check. On API startup:

1. Alembic initializes/upgrades the PostgreSQL schema.
2. The deterministic seed inserts missing framework questions, threats, controls, source statistics and fictional organizations.
3. FastAPI starts and becomes healthy.
4. Nginx serves the compiled React UI and proxies `/api/` to the FastAPI container.

The seed is **idempotent**: normal restarts do not duplicate the demo records or intentionally replace updated records.

### Addresses

| Service | URL | Notes |
|---|---|---|
| **Application** | http://localhost:3200 | React UI, recommended entry point |
| **API Swagger** | http://localhost:8200/docs | FastAPI OpenAPI documentation |
| **API health** | http://localhost:8200/api/v1/health | Database status |
| **OpenAPI JSON** | http://localhost:8200/openapi.json | Full endpoint specification |
| **PostgreSQL** | `127.0.0.1:55433` | DB `sme_cra`; credentials in `.env` |

If you change `WEB_PORT` / `API_PORT` / `DB_PORT` in `.env`, use the changed host ports. **Internal container ports** remain `frontend:80`, `api:8000` and `db:5432`.

**Important frontend/API association:** React calls `fetch('/api/v1/...')` on the **same web origin**. Nginx proxies `/api/` to `http://api:8000`; the frontend does not hard-code `localhost:8200`. The built SPA also supports refresh/deep links through `try_files ... /index.html`.

## 4. Quick health and data validation

```bash
docker compose ps
bash scripts/check.sh

curl -s http://localhost:8200/api/v1/health
curl -s http://localhost:8200/api/v1/dashboard/overview
```

Expected freshly initialized seed:

| Dataset | Count |
|---|---:|
| Synthetic SME company profiles | 30 |
| Industry categories | 6 |
| Security questionnaire items | 36 |
| Populated questionnaire answers | 1,080 |
| Risk records | 180 |
| Threat categories | 12 |
| Mitigation controls | 15 |
| Financial demonstration scenarios | 5 |
| Published source registry entries | 8 |
| Published statistical observations | 11 |
| Documented real-world case studies | 4 |

If user-entered or modified data is present, totals can differ.

## 5. Frontend pages and associated backend API

| Frontend route | Main API route(s) | User interaction |
|---|---|---|
| `/dashboard` | `/dashboard/overview`, `/dashboard/maturity`, `/dashboard/heatmap`, `/risks` | KPIs, risk heatmap, maturity and priorities |
| `/organizations` | `/organizations`, `/organizations/{id}/assets` | Create profiles, inspect/create assets |
| `/assessments` | `/questionnaire`, `/assessments`, `/assessments/{id}/answers` | Choose/create assessments, edit questions, calculate score |
| `/risks` | `/risks`, `/threats`, `/risks/{id}/score` | Create risk, review/edit likelihood/impact, rank risk |
| `/research` | `/research/sources`, `/research/statistics`, `/research/cases` | Published studies and genuine organizational case |
| `/financial` | `/financial/calculate` | Financial risk/ROI calculator |
| `/mitigation` | `/mitigation/recommendations` | Annual security budget and selected safeguards |
| `/scenarios` | `/scenarios`, `/scenarios/{code}/run` | Five working scenario simulations |
| `/reports` | `/reports/assessment/{id}.pdf`, `.xlsx`, `.csv` | Export management report and assessment evidence |

All API paths above have prefix `/api/v1`. Run the automated mapping validator:

```bash
python3 scripts/validate-routes.py   # developer check; needs local FastAPI Python packages
bash scripts/validate-routes-http.sh  # live runtime check; needs only python3, curl not required
# Expected: PASS: 9 frontend routes mapped to 32 OpenAPI operations
```

The full, method-specific route contract is in `docs/ROUTE_MATRIX.md` and `docs/route-contract.json`.

## 6. PGDM demo workflow

1. Open `http://localhost:3200/dashboard` and explain the overall SME risk overview.
2. Go to **Research evidence** and reference the TTBS–CMR Indian SME survey and CERT-In statistics; open an original source.
3. In **SME organizations**, choose one of the 30 fictional companies in the top-right filter.
4. Open **Risk questionnaire**, choose its assessment, review the six NIST functions and adjust a score. Press **Save and calculate** to update the maturity score.
5. Open **Risk register** and review the 5×5 likelihood/impact matrix, severity classes and factor ratings.
6. Open **Mitigation planner**, change the annual budget and observe the recommended proposed controls.
7. Open **Scenario laboratory**, select SC02: Manufacturing Ransomware, and press **Run scenario**. Expected default **net annual benefit ₹2,08,000** (hypothetical).
8. Open **Financial analytics** to adjust probability/loss assumptions and recalculate EAL and ROI.
9. Open **Reports & exports**, choose the company assessment and download the management PDF, Excel workbook, and raw CSV.

For a full 12-step script, see `docs/DEMO_SCRIPT.md`.

## 7. Scoring methodology (transparent project model)

**Cybersecurity maturity:** Answers score 0–4, across Govern, Identify, Protect, Detect, Respond and Recover. Function weights: GV 15%, ID 15%, PR 25%, DE 15%, RS 15%, RC 15%. The 0–100% index is **not an official NIST score**.

**Likelihood:**

```text
likelihood = clamp(round_half_up(
    0.30 * exposure + 0.50 * control_gap + 0.20 * threat_activity
), 1, 5)
```

**Impact:** Highest of financial, operational, privacy, legal and reputation ratings (each 1–5).

**Risk:** `likelihood × impact`, giving Low 1–4, Moderate 5–9, High 10–16, Critical 17–25.

**Residual:** Seeded residual scores are **projected hypotheses**. Do not treat them as validated safeguards or proven reduction.

**Financial:**

```text
EAL_before = P_before * conditional_loss_before
EAL_after  = P_after  * conditional_loss_after
annual_loss_reduction = EAL_before - EAL_after
net_annual_benefit = annual_loss_reduction - annual_control_cost
ROI_percent = 100 * net_annual_benefit / annual_control_cost
```

The expected-annual-loss probability inputs are **independent assumptions**, not inferred from risk score or survey incident prevalence.

**Mitigation selection:** An explicitly labeled greedy heuristic ranks control-associated risk points per illustrative annual control cost, then selects controls within the budget. It is not a validated financial optimization solver.

More methodological detail: `docs/RESEARCH_METHOD.md`.

## 8. Tests

### Containerized Python tests

```bash
docker compose run --rm --no-deps api pytest -q tests
```

### Route/interface consistency

```bash
bash scripts/validate-routes-http.sh
```

### Browser and container smoke test

```bash
docker compose ps
bash scripts/check.sh
curl -I http://localhost:3200/dashboard
curl -I http://localhost:3200/risks
curl http://localhost:3200/api/v1/health
```

Then open every sidebar page in a real browser and check DevTools → Network. For live UI requests, none should return 404, 405 or 502. Verify questionnaire save, risk create, scenario run and exports. The CSV/PDF/Excel files should contain values associated with the chosen assessment.

**Validation performed when packaging:** Python API and scoring tests passed (9 tests), Alembic SQLite initial migration executed, idempotent seed ran twice, TypeScript source syntax parsed, and the route-to-OpenAPI contract passed. Docker image build and browser integration could **not** be run in the packaging environment because Docker and network access to npm were unavailable. Run the Compose build and browser smoke tests on your workstation before using it in the viva.

## 9. Dataset and database organization

The schema uses these primary tables: `organizations`, `assets`, `questionnaire_items`, `assessments`, `assessment_answers`, `threats`, `risks`, `controls`, `sources`, `source_statistics`, `case_studies`, and `scenario_runs`. PostgreSQL data persists in Docker volume `sme_cra_postgres`.

Database schema is initialized by Alembic revision `0001_initial`; future changes must introduce new migrations. Current baseline uses SQLAlchemy table metadata inside the first migration for a fresh installation. Future deployments should not use destructive downgrades on real data.

### Adding your own SME data

1. Open **SME organizations** → **New SME**.
2. Fill company business attributes and select the created organization.
3. Add assets in the **Asset inventory** section.
4. Open **Risk questionnaire** → **New assessment**. Answer the 36 questions and save.
5. Open **Risk register** → **Create risk**. Choose assessment, asset and threat, then enter exposure, control gap, threat activity and five impact ratings.
6. Analyze, simulate and export the assessment.

Note: The baseline does not authenticate assessors. **Do not enter confidential real company data** until access control and secure storage are implemented.

## 10. Operations

```bash
# Status and logs
docker compose ps
docker compose logs -f api
docker compose logs -f frontend

# Rebuild after code changes
docker compose up -d --build

# Stop without deleting saved data
docker compose down

# Back up PostgreSQL to a timestamped custom-format dump
bash scripts/backup-db.sh

# Restore a previous dump to the controlled local environment
bash scripts/restore-db.sh backups/sme-cra-YYYYMMDDTHHMMSSZ.dump

# Reseed missing demonstration records (non-destructive)
bash scripts/reseed-demo.sh

# WARNING: removes ALL project database data and regenerates demo database
bash scripts/reset-demo.sh
```

### Rollback procedure

1. Back up the current database before upgrading: `bash scripts/backup-db.sh`.
2. Retain the previous release folder/ZIP and a database dump made before that release's migrations.
3. To roll back **code only**, stop the new release and restart the old release from its folder.
4. If schema compatibility prevents the old code from running, restore its matching **pre-upgrade database backup** in a controlled local environment. This replaces current database state and can lose newer changes.
5. Run route checks, health checks and an export test after rollback.

No automatic non-destructive database downgrade is promised. The first Alembic migration's downgrade deletes tables and should **not** be executed against preserved project data.

### Troubleshooting

| Symptom | Check / fix |
|---|---|
| Frontend shows 502 | `docker compose ps`; ensure API is healthy; `docker compose logs --tail=100 api` |
| API cannot connect to database | `docker compose logs db`; check `.env` credentials, database health and Docker network |
| UI deep link shows 404 | Use `frontend/nginx.conf` with `try_files $uri $uri/ /index.html` and rebuild |
| API returns 404/405 | Verify frontend request method/path against `docs/route-contract.json`; run validator |
| DB host port already used | Change `DB_PORT` in `.env` and restart |
| Frontend host port already used | Change `WEB_PORT` in `.env`, restart, use the new URL |
| npm install fails in build | Confirm Docker host's Internet/DNS and npm registry connectivity |
| Blank dashboard | Confirm seed logs, API response and React browser console/network tab |
| No user assessment/risk shown | Select the target organization in the header and create its assessment/assets first |
| `psycopg` connection problem | Ensure Docker Compose dependencies and API health; inspect `DATABASE_URL` generated from `.env` |
| Report export fails | Check API logs for missing package or invalid assessment; test endpoint in Swagger |

## 11. Security and feature boundaries

**Included now:** Local-only default port exposure, structured validation, SQL-backed application, editable assessments and risk records, transparent calculations, research source registry, scenario simulation and report export.

**Not included yet:** User authentication/RBAC, production tenancy isolation, secure evidence uploads, comprehensive audit trail, full original survey import, control-by-control NIST/CIS framework mappings, verified residual control effectiveness, advanced portfolio risk optimization, custom legal-compliance workflow, and production monitoring/deployment hardening.

Therefore **do not publish these services to the Internet** or use this prototype as a security assessment service for confidential client data without further hardening.

## 12. Proposed next versions

- **SME-CRA-1.1:** Auth and role-based access, organization isolation, evidence workflow, full threat/control mappings, detailed portfolio-level financial optimization, assessment version history and audit log.
- **SME-CRA-1.2:** Published research/source management UI, original SME survey import and consent, historical assessment comparisons, advanced report templates, paper-ready graphics and institutional final report bundle.
- **SME-CRA-2.0 (optional):** External integrations for authorized cybersecurity data collection, validated benchmark models and more rigorous statistical evaluation.

## 13. Key references

- Tata Tele Business Services / CMR. *SME Digital Insights on Cybersecurity* (2026): https://www.tatatelebusiness.com/whitepapers/from-reactive-to-real-time-the-strategic-imperative-for-sme-cybersecurity/
- Government of India / CERT-In (2026). *Assistance to States to Tackle Cyber Incidents*: https://www.pib.gov.in/PressReleasePage.aspx?PRID=2244504&lang=1
- UK Government (2026). *Cyber Security Breaches Survey 2025/2026*: https://www.gov.uk/government/statistics/cyber-security-breaches-survey-20252026/cyber-security-breaches-survey-20252026
- NIST (2024). *CSF 2.0 Small Business Quick-Start Guide, SP 1300*: https://csrc.nist.gov/pubs/sp/1300/final
- US HHS (2025). *OCR HIPAA ransomware investigation with Neurology Practice*: https://www.hhs.gov/press-room/ocr-hipaa-racap-np.html

---

**Project emphasis:** Explainable business risk, evidence, management decisions and academic clarity — not cybersecurity scanning or unvalidated claims of protection.
=======
# Cybersecurity-Risk-Assessment-for-SMEs
Cybersecurity Risk Assessment for SMEs DOC
>>>>>>> 814149a3b3bd247bd2eb659d202351d05c4cabf6
