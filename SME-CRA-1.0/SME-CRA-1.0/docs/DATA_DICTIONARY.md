# SME-CRA 1.0 Data Dictionary

**Data provenance:** Research `sources` and `source_statistics` are published aggregates; organizations and risks seeded by the app are fictional; `case_studies` are documented cases; manually entered records are user-provided and unverified.

## `case_studies`

| Field | SQL type | Required | Reference |
|---|---|---|---|
| `code` | `VARCHAR(12)` | Yes | PK |
| `organization` | `VARCHAR(160)` | Yes | — |
| `sector` | `VARCHAR(90)` | Yes | — |
| `incident_date` | `DATE` | No | — |
| `publication_date` | `DATE` | No | — |
| `summary` | `TEXT` | Yes | — |
| `consequence` | `TEXT` | Yes | — |
| `financial_loss` | `FLOAT` | No | — |
| `currency` | `VARCHAR(3)` | No | — |
| `source_url` | `TEXT` | Yes | — |

## `controls`

| Field | SQL type | Required | Reference |
|---|---|---|---|
| `code` | `VARCHAR(10)` | Yes | PK |
| `name` | `VARCHAR(100)` | Yes | — |
| `description` | `TEXT` | Yes | — |
| `threat_codes` | `JSON` | Yes | — |
| `annual_cost_inr` | `FLOAT` | Yes | — |
| `likelihood_step` | `INTEGER` | Yes | — |
| `impact_step` | `INTEGER` | Yes | — |

## `organizations`

| Field | SQL type | Required | Reference |
|---|---|---|---|
| `id` | `VARCHAR(36)` | Yes | PK |
| `code` | `VARCHAR(30)` | Yes | — |
| `name` | `VARCHAR(150)` | Yes | — |
| `sector` | `VARCHAR(60)` | Yes | — |
| `employee_count` | `INTEGER` | Yes | — |
| `annual_turnover_inr` | `FLOAT` | Yes | — |
| `investment_inr` | `FLOAT` | Yes | — |
| `annual_it_budget_inr` | `FLOAT` | Yes | — |
| `annual_cyber_budget_inr` | `FLOAT` | Yes | — |
| `is_synthetic` | `BOOLEAN` | Yes | — |
| `created_at` | `DATETIME` | Yes | — |

## `questionnaire_items`

| Field | SQL type | Required | Reference |
|---|---|---|---|
| `code` | `VARCHAR(8)` | Yes | PK |
| `function` | `VARCHAR(12)` | Yes | — |
| `text` | `TEXT` | Yes | — |
| `version` | `VARCHAR(15)` | Yes | — |

## `scenario_runs`

| Field | SQL type | Required | Reference |
|---|---|---|---|
| `id` | `VARCHAR(36)` | Yes | PK |
| `scenario_code` | `VARCHAR(10)` | Yes | — |
| `inputs` | `JSON` | Yes | — |
| `results` | `JSON` | Yes | — |
| `created_at` | `DATETIME` | Yes | — |

## `sources`

| Field | SQL type | Required | Reference |
|---|---|---|---|
| `code` | `VARCHAR(10)` | Yes | PK |
| `title` | `TEXT` | Yes | — |
| `publisher` | `VARCHAR(140)` | Yes | — |
| `url` | `TEXT` | Yes | — |
| `year` | `INTEGER` | Yes | — |
| `population` | `TEXT` | Yes | — |
| `methodology_note` | `TEXT` | Yes | — |

## `threats`

| Field | SQL type | Required | Reference |
|---|---|---|---|
| `code` | `VARCHAR(10)` | Yes | PK |
| `name` | `VARCHAR(100)` | Yes | — |
| `category` | `VARCHAR(75)` | Yes | — |
| `description` | `TEXT` | Yes | — |

## `assessments`

| Field | SQL type | Required | Reference |
|---|---|---|---|
| `id` | `VARCHAR(36)` | Yes | PK |
| `organization_id` | `VARCHAR(36)` | Yes | organizations.id |
| `status` | `VARCHAR(20)` | Yes | — |
| `model_version` | `VARCHAR(15)` | Yes | — |
| `maturity_score` | `FLOAT` | No | — |
| `completeness_score` | `FLOAT` | Yes | — |
| `created_at` | `DATETIME` | Yes | — |

## `assets`

| Field | SQL type | Required | Reference |
|---|---|---|---|
| `id` | `VARCHAR(36)` | Yes | PK |
| `organization_id` | `VARCHAR(36)` | Yes | organizations.id |
| `name` | `VARCHAR(150)` | Yes | — |
| `asset_type` | `VARCHAR(60)` | Yes | — |
| `criticality` | `INTEGER` | Yes | — |
| `internet_exposed` | `BOOLEAN` | Yes | — |

## `source_statistics`

| Field | SQL type | Required | Reference |
|---|---|---|---|
| `id` | `VARCHAR(36)` | Yes | PK |
| `source_code` | `VARCHAR(10)` | Yes | sources.code |
| `metric` | `VARCHAR(140)` | Yes | — |
| `value` | `FLOAT` | Yes | — |
| `unit` | `VARCHAR(40)` | Yes | — |
| `period` | `VARCHAR(25)` | Yes | — |
| `geography` | `VARCHAR(45)` | Yes | — |
| `denominator` | `VARCHAR(160)` | Yes | — |

## `assessment_answers`

| Field | SQL type | Required | Reference |
|---|---|---|---|
| `id` | `VARCHAR(36)` | Yes | PK |
| `assessment_id` | `VARCHAR(36)` | Yes | assessments.id |
| `question_code` | `VARCHAR(8)` | Yes | questionnaire_items.code |
| `score` | `INTEGER` | No | — |
| `response_status` | `VARCHAR(12)` | Yes | — |
| `evidence_status` | `VARCHAR(20)` | Yes | — |
| `notes` | `TEXT` | Yes | — |

## `risks`

| Field | SQL type | Required | Reference |
|---|---|---|---|
| `id` | `VARCHAR(36)` | Yes | PK |
| `assessment_id` | `VARCHAR(36)` | Yes | assessments.id |
| `asset_id` | `VARCHAR(36)` | Yes | assets.id |
| `threat_code` | `VARCHAR(10)` | Yes | threats.code |
| `title` | `VARCHAR(180)` | Yes | — |
| `exposure` | `INTEGER` | Yes | — |
| `threat_activity` | `INTEGER` | Yes | — |
| `control_gap` | `FLOAT` | Yes | — |
| `impact_financial` | `INTEGER` | Yes | — |
| `impact_operational` | `INTEGER` | Yes | — |
| `impact_privacy` | `INTEGER` | Yes | — |
| `impact_legal` | `INTEGER` | Yes | — |
| `impact_reputation` | `INTEGER` | Yes | — |
| `inherent_l` | `INTEGER` | Yes | — |
| `inherent_i` | `INTEGER` | Yes | — |
| `inherent_score` | `INTEGER` | Yes | — |
| `residual_l` | `INTEGER` | No | — |
| `residual_i` | `INTEGER` | No | — |
| `residual_score` | `INTEGER` | No | — |
| `residual_status` | `VARCHAR(20)` | Yes | — |
| `status` | `VARCHAR(20)` | Yes | — |
| `notes` | `TEXT` | Yes | — |

