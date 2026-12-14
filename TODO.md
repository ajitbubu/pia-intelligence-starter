# Data Safeguard PIA Intelligence Engine — TODO & Delivery Plan

**Status:** baseline prototype verified; production implementation pending.  
**Default architecture:** ML-first, generative LLM disabled, mandatory human review.  
**Planning baseline:** 2026-12-14. The sprint durations, staffing and owners below are proposed, not commitments.

Use this as the team's active checklist. Keep [requirements](docs/specs/pia-intelligence/spec.md), [architecture](docs/specs/pia-intelligence/architecture.md), [delivery plan](docs/specs/pia-intelligence/plan.md), [task dependencies](docs/specs/pia-intelligence/tasks.md), [security](docs/specs/pia-intelligence/threat-model.md) and [acceptance criteria](docs/specs/pia-intelligence/acceptance-criteria.md) as the technical reference. Update checkboxes only with linked PR, test evidence and reviewer sign-off. A checked prototype item does not imply production readiness.

## Phase status and owners

| Phase | Proposed duration | Proposed accountable team | Status | Exit |
| --- | --- | --- | --- | --- |
| Baseline | Complete | Engineering | Prototype only | Starter + SDD present, local tests |
| 0 — Discovery and design | 1–2 weeks | Architect, Product, Security, Privacy SME | TODO | Contracts and decisions approved |
| 1 — Secure data foundation | 2 weeks | Backend, Platform | TODO | Secure ingestion and tenant authorization |
| 2 — Search and retrieval | 2 weeks | ML, Search | TODO | Authorized search and benchmark |
| 3 — ML inference and rules | 2 weeks | ML, Backend | TODO | Typed, grounded recommendations |
| 4 — Historical / process / UI integration | 2 weeks | ML, Backend, PIA frontend | TODO | End-to-end review and integrations |
| 5 — Calibration, security, UAT | 2 weeks | QA, SME, Security, DevOps | TODO | Strict ML-only release gates |
| 6 — Optional private LLM | 2–4 weeks, optional | Security, ML, Platform | Not authorized / optional | Separate approval and controls |

Estimated strict-mode sequence: 11–12 weeks after prerequisites are available; optional synthesis adds 2–4 weeks if justified. Parallelize compatible tasks; adjust dates after capacity and dependency review. No optional LLM tasks block strict release.

## Baseline — completed in synthetic prototype

- [x] Starter source and full SDD artifacts synchronized to main.
- [x] Synthetic evidence ingestion, TF-IDF retrieval, bounded rules, supported/partial/conflict/unknown outputs and citations.
- [x] Template mapping, process comparison, manual accept/edit/reject, stale revision and demo tenant isolation.
- [x] Local reference test suites: 22 starter + 12 SDD tests passed; synthetic calibration smoke tested.
- [x] Generative LLM not called by default; optional router disabled.
- [ ] Verify clean dependency installation and Docker build in approved CI; record SBOM and scan.
- [ ] Replace demo-only in-memory repository and temporary tokens before real customer data. No production readiness or accuracy claims.

## Phase 0 — Discovery and design (P0)

Owners: Architect, product, privacy SME, security; dependencies: actual PIA/RoPA/CDD system owners.

- [ ] **PIA-001** Discover existing PIA, RoPA, CDD and SSO contracts; document tenant/BU/assignment/document scopes, identity claims, versioned IDs, RBAC and authorization.
  - [ ] Confirm API payloads, authentication, limits, failure semantics and existing PIA draft/review flow.
  - [ ] Approve data residency, KMS, retention/deletion/legal holds, evidence scope and source precedence.
  - [ ] Approve questionnaire taxonomy, stable control IDs, answer types, dependencies, template versioning, locales and process predicates.
  - [ ] Obtain 20 representative authorized/synthetic assessments and SME availability; define evaluation and baseline BU time.
  - [ ] Record ADRs, owners, actual dates, capacity, model license and approved registry.
- [ ] Decide repository visibility and organizational access before adding proprietary data or model weights.

**Exit:** Signed integration contract, decision ledger and privacy/security scope. No assumption of customer data access.

## Phase 1 — Secure data foundation (P0)

Owners: Backend, Platform, Security. Dependencies: PIA-001.

- [ ] **PIA-002** Canonical PostgreSQL migration, composite tenant FKs, RLS and scoped service grants; enforce OIDC and verified principal; no demo auth in production. Add outbox, idempotency, immutable snapshots, audit metadata and ACL epochs. Depends on 001.
- [ ] **PIA-003** Streaming evidence intake, upload size/type/signature controls, quarantine, malware scan, parser sandbox, timeout, encrypted object storage and integrity hash. Depends on 002.
- [ ] **PIA-004** Local PDF/DOCX/XLSX and OCR parser, page/section/table/character offset provenance, chunk normalization and typed metadata. Depends on 003.
- [ ] Set up approved private runtime and dependency lock, secret manager, backups, network policy, health checks, bounded jobs and log redaction.

**Exit:** Cross-tenant tests, malicious upload denial, page/table offsets, no raw evidence in telemetry; secure state and authorized access.

## Phase 2 — Search and retrieval (P0/P1)

Owners: ML, Search, Backend.

- [ ] **PIA-005** Implement immutable template registry, option IDs, versioned applicability and branching rules; test conditional and unknown states. Depends on 001.
- [ ] **PIA-006** Deploy approved Solr config, schema/index outbox, ACL prefilters, canonical reauthorization, reconciliation, tombstone and tenant isolation. Depends on 002, 004.
- [ ] **PIA-007** Implement BM25, locally hosted approved embeddings, RRF/semantic rerank; compare with TF-IDF baseline on holdout by domain/type; report Recall@10 and failure slices. Depends on 006.
- [ ] Validate model artifact checksums, vector dimensions, reindex/version strategy and search request injection controls.

**Exit:** No unauthorized/stale hits, reproducible retrieval benchmark, approved model and index manifest.

## Phase 3 — ML inference and deterministic reasoning (P1)

Owners: ML, Backend, Privacy SME.

- [ ] **PIA-008** Implement question router, curated hypotheses and facet/option definitions. Depends on 005.
- [ ] **PIA-009** Train/evaluate local NLI encoder for entailment, contradiction and neutral; validate per-class metrics; neutral must never become No. Depends on 007, 008.
- [ ] **PIA-010** Implement extractive QA with no-answer threshold, exact valid source offsets, independent facet evidence and scope matching. Depends on 007, 008.
- [ ] **PIA-011** Build binary/single/multi-choice classifiers and deterministic text/typed assembly; option IDs, unknown options, missing facets, evidence precedence, rule version and conflicts. Depends on 009, 010.
- [ ] Develop privacy taxonomy, NER, relationship extraction, fact provenance and rule validation. Keep confidence null pending calibration.
- [ ] Prepare golden datasets: independent SME adjudication, grouped lineage splits, temporal and adversarial samples; no unapproved customer training.

**Exit:** Evidence-backed typed responses and safe abstention; contradictions cannot auto-resolve; evaluation evidence.

## Phase 4 — Historical intelligence, integrations and review (P1)

Owners: ML, Backend, PIA frontend, Product.

- [ ] **PIA-012** Historical template mapping and curator UI; exact/equivalent/partial/split/merge/new/removed; revalidate old answers against current scope. Depends on 005, 007.
- [ ] **PIA-013** Build authenticated read-only RoPA/CDD connectors and scoped snapshot provenance; no raw CDD rows unless explicitly authorized. Depends on 001, 004.
- [ ] **PIA-014** Process/fact graph comparison and change UI: systems, purposes, assets, recipients, controls, retention and transfers; not observed is not removed. Depends on 013.
- [ ] **PIA-016** Durable assessment/suggestion API, job polling, retry/cancel, versioned authorization, stale revision and idempotency. Depends on 002, 011.
- [ ] **PIA-017** BU review with evidence citations, missing/conflict indicators, accept/edit/reject, explicit resolution and existing PIA draft integration. Depends on 016. Never auto-submit or approve.
- [ ] Run scoped connector contract tests, accessibility checks and draft-review UAT using synthetic/approved fixtures.

**Exit:** Complete ML-only vertical slice with authorized historical context, process differences and mandatory BU review.

## Phase 5 — Calibration, security, testing and strict-mode release (P0 release gate)

Owners: ML, QA, SME, SRE/DevOps, Security.

- [ ] **PIA-015** Train confidence model (logistic regression baseline vs XGBoost), calibrate on independent data; evaluate Brier/ECE and coverage/accuracy by type, approve model registry and rollback. Depends on 009–014. If inadequate data, confidence remains null.
- [ ] **PIA-018** Implement purge lifecycle, immediate tombstone/access revocation, index/cache/graph/object/dataset deletion reconciliation, backup restore deletion ledger and audit retention. Depends on 002, 006.
- [ ] **PIA-019** Complete threat-model T01–T18, SBOM, dependency scans, independent penetration review, cross-tenant and ACL race tests, canary DLP, parser and model supply-chain checks. Depends on 003–018. No open critical/high issues.
- [ ] **PIA-020** Strict-mode E2E with LLM runtime absent, load/performance, backup/restore, concurrency, UAT, release acceptance and rollback runbook. Depends on 019.
- [ ] Establish release approvals, incident response, metrics with no raw content, support handoff and pilot feedback process.

**Exit:** Security and product sign-off, signed traceability FR → test → result → evidence → owner; no external inference; release only after all non-optional gates.

## Phase 6 — Optional private LLM (P3; separate go/no-go)

Owners: Security, ML, Platform; activation only if measured capability gap and tenant approval.

- [ ] **PIA-021** Tenant policy, task allowlist, local privacy transformation/data minimization, full input/output DLP, strict schema, independent grounding, fail-closed behavior and emergency disable. Depends on 020.
- [ ] **PIA-022** Isolated private inference deployment with approved model hash/license, no external network, tools, raw document access, secrets or vault access; test canaries, prompt injection, stale policy, output validation and independent rollout. Depends on 021.
- [ ] Prove absence/disable/timeout/DLP failure never blocks core ML/manual workflow. Re-run strict-mode tests without model service.
- [ ] Document residual re-identification/leakage risks, independent security approval and customer deployment policy.

**Exit:** Separate sign-off. No external LLM endpoint. Never invoke an LLM because evidence is missing or contradictory; no automatic assessment approval.

## Release acceptance checklist (proposed thresholds; not achieved metrics)

See [acceptance-criteria.md](docs/specs/pia-intelligence/acceptance-criteria.md). Approve thresholds before final test, record hardware, denominators and slices.

- [ ] Core requirements FR-01–09, 11–13 execute without LLM.
- [ ] Recall@10 >=95% answer-bearing queries.
- [ ] Supported Boolean accuracy >=95%; choice macro F1 >=90%; unknown recall >=95%.
- [ ] Free-text factual completeness >=90%; no invented facts.
- [ ] Citation semantic support >=98%; authorized IDs/offsets 100%.
- [ ] Missing/conflict recall each >=95%; zero unsupported auto-resolution.
- [ ] Correct template mappings >=90%; curator confirms split/merge.
- [ ] Graph edge F1 >=85%; no unsupported confirmed removals.
- [ ] Confidence ECE <=0.05 and Brier better than baseline, or null.
- [ ] Zero observed prohibited canaries; T01–T18 pass; no high/critical open; zero observed is not proof of zero risk.
- [ ] Human review 100%; reject stale/concurrent/incomplete submissions.
- [ ] Proposed benchmark: 100 questions / 250 pages / 10 concurrent; p95 <10 minutes.
- [ ] Pilot median BU active-time reduction >=50% against manual baseline at equivalent quality.
- [ ] Immediate denial on deletion/revocation and purge per approved tenant SLA.
- [ ] Optional LLM remains off by default; optional output verified; failures preserve core workflow.

## Operating cadence

- [ ] Assign named DRI and reviewer for each task; create GitHub issues/PRs as needed, link from the checklist.
- [ ] Weekly review: phase status, completed checklist items, blockers, evidence, next milestone; update actual dates, not estimates alone.
- [ ] Before closing any task: code review, positive and negative tests, documentation/version updates, no secrets, and signed acceptance where required.
- [ ] Review changes with Privacy SME and security when model, authorization, retention or disclosure behavior changes.

Proposed staffing: 2 ML engineers, 2 backend engineers, 1 frontend engineer, 1 QA engineer, shared DevOps/SME/security. Delivery depends on contracts, approved dataset and infra availability. If labeled data is unavailable, keep manual/lexical baseline and do not claim accuracy or calibrated confidence.
