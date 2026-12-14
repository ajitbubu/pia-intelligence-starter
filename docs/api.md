# Local synthetic API
All paths except health require generated bearer token. No supplied tenant/actor fields. Single fixture assignment hr per tenant.
| Method | Path | Body/result |
|---|---|---|
| GET | /health | mode and health |
| GET | /v1/assessments/hr | question metadata/revision |
| POST | /v1/assessments/hr/evidence | title, source CURRENT/HISTORICAL/ROPA, text |
| GET | /v1/assessments/hr/evidence/{id} | authorized evidence |
| DELETE | /v1/assessments/hr/evidence/{id} | invalidate suggestions |
| POST | /v1/assessments/hr/analyze | expected_revision |
| GET | /v1/assessments/hr/suggestions | suggestions |
| POST | /v1/assessments/hr/suggestions/{id}/review | action ACCEPT/EDIT/REJECT, expected_revision, edited_answer and reason as applicable |
| GET | /v1/assessments/hr/process-changes | before/current facts, provenance |
| GET | /v1/assessments/hr/template-mapping | proposed curated version mappings |

Review response retains original recommendation and records manual outcome. Conflict/partial/unknown cannot be accepted as supported; manual EDIT requires explanation and type-valid value, does not change underlying evidence status. Multi-choice unknown options require acknowledgment for acceptance. Stale/mismatched IDs rejected. There is no assessment submission route. Existing PIA application must separately authorize and persist manual drafts and control resolution. API is synchronous and bounded in demo. Production contract in SDD differs (async jobs, actual authorization, persistence); do not assume this prototype API is final.
