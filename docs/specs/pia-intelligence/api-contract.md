# API contract v1 (proposed)
See schemas/openapi.yaml for machine-readable starter. All routes authenticate OIDC bearer token (verify signature, issuer/audience/exp/nbf, algorithm, scope); service principal mapped to tenant and grant IDs server-side. Check assessment assignment and object authorization on every request. Cross-tenant/unauthorized object IDs return generic 404. 401 invalid auth, 403 insufficient operation scope, 409 stale/replay mismatch, 413 too large, 422 validation, 429 quota, 503 dependency. Error body {code,message,trace_id}; never include internal text. No raw evidence in job/errors.

| Method path | Request | Response |
|---|---|---|
| POST /v1/assessments/{assessment_id}/evidence | multipart file; version metadata; Idempotency-Key | 202 evidence ID + job ID |
| POST /v1/assessments/{assessment_id}/analysis | template_revision, assessment_revision, evidence_ids | 202 job ID |
| GET /v1/jobs/{job_id} | authorized scope | status, progress, safe error codes |
| POST /v1/jobs/{job_id}/cancel | Idempotency-Key | 202 |
| GET /v1/assessments/{assessment_id}/suggestions | cursor, limit <=100 | suggestion DTO, revision + status |
| POST /v1/suggestions/{suggestion_id}/reviews | action, edited answer if EDIT, reason, expected revision + If-Match | reviewed draft ID |
| GET /v1/evidence/{evidence_id}/spans/{chunk_id} | authorized scope | bounded span and locator |
| DELETE /v1/evidence/{evidence_id} | approved deletion permissions, If-Match | 202 purge job |
| POST /v1/templates/mappings | old/new revisions | proposed mappings for curator review |
| GET /v1/assessments/{assessment_id}/process-changes | approved process snapshot | changes and citations |
| GET /v1/tenants/me/ai-policy | admin scope | policy version/mode |
| PUT /v1/tenants/me/ai-policy | approved admin, If-Match | updated policy version |

Idempotency key scoped to actor+tenant+route+request hash; same key different payload →409. Persist response atomically, bounded retention. Review stale version/ACL/inputs →409 and regenerate. Server resolves immutable question metadata; client cannot supply policy/hypothesis/grants. Pagination opaque signed cursor bound to actor+tenant+filters. Suggestions never include raw source unless separate authorized span endpoint. Use safe rendering. Draft upsert existing PIA idempotently via outbox; never call submit.
Example supported response:
```json
{"id":"s1","question_id":"q-retention","status":"SUPPORTED","answer":{"kind":"FREE_TEXT","value":"7 years after termination"},"confidence":null,"citations":[{"chunk_id":"c1","start":0,"end":25,"facet":"retention"}],"missing":[],"conflicts":[],"revision":1,"requires_review":true}
```
Confidence null until calibrated. Partial answer retains supported facets, not valid final answer. Reason codes in audit; sensitive manual explanations stored as restricted review content, not logs. Actual API integration needs contract review and auth design signoff.
