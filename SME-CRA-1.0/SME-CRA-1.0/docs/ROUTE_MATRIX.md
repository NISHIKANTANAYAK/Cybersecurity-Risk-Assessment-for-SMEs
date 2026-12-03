# Frontend-to-backend route matrix

Every frontend navigation route is associated with **real HTTP operations**. React accesses `/api/v1/...` through Nginx, which proxies to the `api` service; the browser does not call the backend's host port directly.

| React page | Core FastAPI methods | Data / interaction |
|---|---|---|
| `/dashboard` | GET `/dashboard/overview`, `/dashboard/maturity`, `/dashboard/heatmap`, `/risks` | KPI summary, maturity chart, severity matrix, priorities |
| `/organizations` | GET/POST `/organizations`, GET/POST `/organizations/{organization_id}/assets` | Profile creation/selection and asset inventory |
| `/assessments` | GET `/questionnaire`, GET/POST `/assessments`, GET `/assessments/{assessment_id}`, PUT `/assessments/{assessment_id}/answers`, POST `/assessments/{assessment_id}/calculate` | 36 questions, saved answers, maturity scores |
| `/risks` | GET/POST `/risks`, GET `/threats`, POST `/risks/{risk_id}/score`, GET `/dashboard/heatmap` | Create and review risk exposures, edit ratings |
| `/research` | GET `/research/sources`, `/research/statistics`, `/research/cases` | Documented, cited secondary research |
| `/financial` | POST `/financial/calculate` | Expected loss and ROI calculator |
| `/mitigation` | GET `/mitigation/recommendations` | Budget-aware proposed controls |
| `/scenarios` | GET `/scenarios`, POST `/scenarios/{scenario_code}/run` | Five financial scenario calculations |
| `/reports` | GET `/assessments`, GET `/reports/assessment/{assessment_id}.pdf`, `.xlsx`, `.csv` | Export evaluated assessment |

All URL paths in the table are prefixed by `/api/v1` when called from the frontend.

## Runtime traffic path

```text
Browser: localhost:3200/dashboard
        ↓ React Router (client navigation)
Browser fetch: GET /api/v1/dashboard/overview
        ↓ Nginx frontend container proxy (/api/)
FastAPI container: api:8000/api/v1/dashboard/overview
        ↓ SQLAlchemy
PostgreSQL: db:5432
        ↓ JSON response
React dashboard renders KPIs and charts
```

## Contract validation

From the extracted project directory:

```bash
python3 scripts/validate-routes.py          # requires local FastAPI Python packages
bash scripts/validate-routes-http.sh  # checks the running Docker API
# PASS: 9 frontend routes mapped to all declared OpenAPI methods
```

The machine-readable contract is in `docs/route-contract.json`. When adding an endpoint, update the page, route matrix and backend tests together.

> Caveat: This static contract check validates declared frontend routes and backend OpenAPI paths, not full browser execution. Browser smoke testing is a separate deployment check.
