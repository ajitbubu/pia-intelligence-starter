# Architecture and data flow
See diagrams/ for editable Mermaid sources. Proposed greenfield integration; existing PIA remains system of record.

| Boundary/component | Function | Failure behavior |
|---|---|---|
| Existing PIA UI/API | Assessment assignment, questionnaire render, manual confirmation, submission | Existing manual workflow continues |
| Intelligence API | Validated principal, authorization, rate limits, idempotency, versioned DTOs | Deny on unavailable auth; 409 stale version |
| Evidence intake | Stream to tenant quarantine, magic/MIME signature, AV, sandbox parsers, size/page/time constraints | Never index unscanned content |
| Workers | Parse PDF/DOCX/XLSX/OCR, detect entities, normalize facts, index | bounded retries; partial status |
| Solr | Authorized derived evidence projection and retrieval | no fallback to unrestricted search |
| PostgreSQL | Evidence manifest, immutable snapshots, suggestions, grants, facts/graph, outbox | atomic transactions, RLS and application checks |
| Object storage | encrypted raw files and OCR artifacts, not accessible by ML inference process directly | key/access failure blocks |
| ML runtime | locally loaded encoder classifiers, span QA and ranking | abstention on failure |
| Rule engine | control applicability, typed answer assembly, source scope/precedence, conflicts | missing/invalid rules require manual input |
| Optional LLM zone | typed minimized facts only, constrained output; no tool/file/search access | bypass/abstain, manual review |
| Audit and telemetry | access/review/model/policy versions, timing only; separate audit access | transaction fails if mandatory audit write fails |

## Job flow
1. Assign and snapshot assessment/template, tenant policy, source versions and ACL epoch; external sources via read-only scoped adapters, no arbitrary URL.
2. Upload: authorize assignment before presign; quarantine; scan and parse in resource-limited separate worker, no macros/remote references; issue immutable byte hash.
3. Extract text spans with document offsets, OCR quality and typed facts. Normalize units, dates, jurisdiction, process scope; distinguish documented/planned/inferred.
4. Index approved chunks with source IDs, ACL tokens, tenant ID; index only necessary text, vectors classified as sensitive. Use outbox + reconciliation to handle Solr lag.
5. For each applicable question retrieve lexical and vector candidates separately, fuse by RRF, rerank, bulk reauthorize canonical IDs, retrieve authorized text only.
6. Determine response strategy from explicit type, curated hypothesis/options/facets. Use NLI for support/contradiction; span QA for text; rules and typed facts for numbers and selections. No generative call required.
7. Resolve only documented precedence (scope/date/current approved policy); mark contradiction otherwise; check dependencies, citation offsets and evidence coverage. Compute calibrated confidence on supported class only.
8. Optional synthesis only when sufficient verified facts exist, not when evidence absent/conflicting. Validate structured result against approved facts; assemble locally. Store suggestion with reproducibility manifest.
9. BU review with If-Match/revision; reauthorize evidence and assignment on action; approved draft plus audit and outbox in one transaction. Existing PIA performs submission/approval.
10. Evidence deletion or ACL revocation: bump epoch, tombstone canonical record, invalidate suggestions and cancel stale jobs before async purge.

## Integration ports
PIA adapter: get_assigned_assessment(actor,id), get_template(version), upsert_reviewed_draft(expected_revision,review_id). RoPA adapter: fetch approved activities by tenant/BU/process IDs/version; CDD adapter: read category findings (not raw rows); historical adapter: approved assessment snapshots and cited evidence with access proof. Version/auth errors never downgrade to broad query. For MVP use fixtures with synthetic data; actual adapters require contract discovery.

## Scaling and consistency
Modular monolith API + workers first. One job per assessment revision, per-tenant concurrency quota. Chunk and question batches; avoid per-question document reparse; caches keyed by tenant + ACL epoch + snapshot + model/policy version, preferably disabled at MVP. Queue stores IDs only. At-least-once delivery, unique dedupe keys and outbox, not exactly-once assumption. Index generations must match snapshot; stale index results dropped. No workers receive unbounded content. Private subnet, separate inference networks, TLS/mTLS, KMS-managed keys and service identities. LLM image is optional, absent in default deployment.

## Decision records
ADR-01 ML-only baseline (accepted brief); ADR-02 Solr (proposed, benchmark with current search); ADR-03 graph relational initially (proposed); ADR-04 no shared customer training (proposed mandatory default); ADR-05 private LLM only (proposed, explicit tenant approval); ADR-06 confidence unknown until calibration (proposed). Document owner sign-offs in plan.md.
