# Data Safeguard | PIA Intelligence Engine
Version 0.1 • implementation proposal • 2026-12-14

## 1. Scope and decision ledger
**Confirmed (meeting):** BU uploads relevant evidence for an assigned PIA; extract facts and match questionnaire; recommend yes/no, choice and free text with confidence; BU manually confirms or rejects; continue existing workflow. Include historical PIAs, changed templates, RoPA and process discovery beyond CDD data elements. 
**Confirmed (current brief):** ML-first and fully functional without generative LLM; optional private privacy-preserving LLM; deliver a developer-ready spec, not a deployed production system.
**Proposed:** Python/FastAPI, PostgreSQL, Apache Solr hybrid retrieval, private workers, encoder-only NLP, deterministic rules and isolated optional synthesis. Baseline is CPU-friendly; model family/thresholds/SLAs are hypotheses. No external inference or shared customer training.
**Open:** actual PIA API/schema, template identifiers, auth/SSO claims and groups, BU delegation, data residency, evidence retention/legal holds, source precedence by control, supported languages, size limits, workload, model licensing, hardware. Product/security owners must approve these before production; do not invent existing contracts.

## 2. Actors / authorization
BU contributor: upload, generate, review only assigned assessment. Privacy reviewer: review existing submission and resolve conflicts under configured role. Template curator: publish versioned questions/control rules/option mappings; cannot see evidence by default. Operator: manages jobs/model manifests, no evidence permission by default. Security admin: tenant policy, no automatic evidence access. Service identities scoped per tenant/job. All object access checks assignment AND document grants; admins are not implicit tenant-wide readers.

## 3. Functional requirements
| ID | Requirement |
|---|---|
| FR-01 | Upload/copy authorized evidence, quarantine, integrity hash, parse OCR/text/tables with page/sheet/cell/section offsets. |
| FR-02 | Retrieve approved historical PIA snapshots, RoPA version and authorized CDD facts; capture provenance, scope, date and source trust. |
| FR-03 | Publish immutable template versions; stable control IDs, question types, option IDs, applicability and dependencies; map changed questions without copying unsupported answers. |
| FR-04 | Retrieve evidence using ACL-prefiltered BM25 and encoder vectors; reauthorize results against canonical ACL before context assembly. |
| FR-05 | Answer BOOLEAN, SINGLE_CHOICE, MULTI_CHOICE, FREE_TEXT, supported date/number via bounded inference/rules; unknown != no; unchecked options != absent. |
| FR-06 | Extract process facts and graph relationships (purpose, systems, recipients, controls, retention, transfer, ownership); compare versions without inferring removal from absence. |
| FR-07 | Provide status, answer, evidence spans, missing facets, conflicts, calibrated confidence (or unavailable), model/rule/input versions; no fabricated sources. |
| FR-08 | BU accepts, edits or rejects; conflict resolution requires explicit reason and authoritative evidence; missing required answers block submission in existing PIA workflow. |
| FR-09 | Invalidate suggestions on evidence, ACL, template, policy or source snapshot revision; preserve prior audit metadata subject to retention. |
| FR-10 | Generative LLM off by default, explicitly enabled per tenant and allowlisted task only; never needed for core workflows. |
| FR-11 | Provide progress, cancel jobs, retry transient failures idempotently, surface partial failures, handle concurrent edits with optimistic version checks. |
| FR-12 | Capture separately approved SME labels for offline training; BU acceptance alone is not truth. |
| FR-13 | Delete/tombstone evidence and derived chunks/vectors/graph/caches/queue payloads per policy; revoke access immediately; preserve only legally authorized audit metadata. |

## 4. Workflow and status
Upload → QUARANTINED → SCANNED → EXTRACTED → INDEXED; failure → FAILED (generic reason, bounded retry); deletion → TOMBSTONED → PURGED. Job: QUEUED/RUNNING/PARTIAL/SUCCEEDED/FAILED/CANCELLED. Suggestion: SUPPORTED, PARTIAL, CONFLICT, INSUFFICIENT, NOT_APPLICABLE (rule validated), ERROR. Review: PENDING → ACCEPTED/EDITED/REJECTED; stale revisions → STALE. Rejection is not answer completion. A reviewed suggestion creates a draft answer transaction, never approves or submits an assessment. Existing workflow validates completeness, branching, reviewer authority.

## 5. Acceptance examples
Given an onboarding policy stating retention seven years after termination, extract value and trigger with citation; if deletion mechanism is also required, return PARTIAL, not SUPPORTED. If historical PIA says five years and new policy seven, classify source scope/effective dates; if unresolved, CONFLICT. If no transfer evidence, INSUFFICIENT, never No. If template adds AI-use question, retrieve fresh evidence; removed questions remain historical. If no LLM container or credentials exist, upload→review works. If a user from another tenant guesses evidence ID, return generic not found, no search hit or audit payload disclosure.

## 6. Nonfunctional requirements (proposed test conditions)
Baseline: 100 questions/250 pages, 10 concurrent assessments on documented hardware; p95 job <10 min excluding upload (benchmark before commitment); progress within 5 s; retry capped at 3; max upload 50 MiB, 500 pages, 100 evidence files/job (configure after workload review). No raw prompts/PII logs. Encrypted storage and transit, egress deny, local model artifacts, least privilege, disaster recovery and deletion rehearsal. Fail closed on auth/index/consent/policy errors. Availability target proposed 99.9% for API, not model correctness. See acceptance-criteria.md.
