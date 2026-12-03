# SME-CRA 1.0 — architecture and data flows

```mermaid
flowchart TB
  U[Researcher / SME Assessor] --> F[React TypeScript SPA]
  F --> N[Nginx static host + reverse proxy]
  N --> A[FastAPI REST API]
  A --> E[Questionnaire / risk scoring engines]
  A --> S[Scenario / financial analytics]
  A --> R[Report generators]
  E --> D[(PostgreSQL 17)]
  S --> D
  R --> D
  P[Published research statistics] -->|Curated, cited seed| D
  T[30 fictional SMEs] -->|Deterministic seed| D
```

- The database container is mounted to `sme_cra_postgres` and accessible on the Docker network; host exposure is loopback-only for optional inspection.
- The API container executes its initial Alembic upgrade and an idempotent demo seed before accepting requests.
- The frontend uses browser-relative `/api/v1` URLs; Nginx forwards to `http://api:8000`. This prevents host/container port mismatches.
- React Router controls UI pages. Backend OpenAPI routes are validated against `docs/route-contract.json`.
- The system does not scan actual SME infrastructure; all evaluations rely on questionnaire data and explicit analytical assumptions.
- Demo data, published aggregate research and user-entered records have distinct provenance labels. No fake responses are presented as surveyed SMEs.

## Security posture

The MVP is for **local, trusted demonstration only**: there is no application login, organization authorization, encrypted evidence store or production perimeter yet. Compose publishes the web/API/database only on `127.0.0.1` by default; do not expose it on a public interface. Phase 1.1 must introduce authentication, authorization, audit records, privacy controls and validated security controls before real-company use.

## Data lineage

| Source | Ingested as | Display / restrictions |
|---|---|---|
| Government reports and industry surveys | `Source` and `Statistic` | Facts with years, populations and direct URLs; never interpreted as per-company probabilities |
| HHS/OAIC documented cases | `CaseStudy` | Incident/publication dates separate; large firms labeled as comparators |
| Demo generator | `Organization`, `Asset`, `Assessment`, `Answer`, `Risk` | Fictional company names, explicit synthetic labels |
| Direct user input | Organization, Asset, Assessment, Risk | User-entered and not independently verified |
| Scenario lab | Static scenario catalogue + `ScenarioRun` | Hypothetical probabilities/costs, each with fixed expected calculation |
