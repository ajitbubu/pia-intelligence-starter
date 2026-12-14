# Canonical data and knowledge graph
PostgreSQL proposed; schema migration examples in schemas/postgres.sql. The PIA application remains authoritative for assignment and submitted answer. Every row tenant-keyed; composite FK prevents cross-tenant linkage. Canonical ACL has grant version and subject IDs. RLS is defense-in-depth with transaction-local tenant from verified service principal; non-owner DB role and FORCE RLS, separate maintenance role; application also checks assignment and document grants. Never accept tenant from JSON. Row-level rules alone do not handle BU/document grants.

| Entity | Key fields |
|---|---|
| assessment | tenant, assessment id, assigned BU, template rev, revision, acl_epoch |
| evidence | tenant/id, assessment id, digest, object key, source version, type, status, effective date |
| grant | tenant, evidence id, subject, epoch, expiry, revoked |
| chunk | tenant/id, evidence id, offsets, page/sheet/cell, normalized text hash, index version |
| job | tenant/id, snapshot hash, status, attempt, idempotency key |
| suggestion | tenant/id, question version, snapshot, status, typed answer, confidence nullable, manifest, revision |
| citation | suggestion, chunk, span, facet, source version |
| review | suggestion, actor, action, reason code, draft revision, timestamp |
| graph node | type, canonical key, source-scoped aliases, normalized label |
| graph edge/fact | subject, predicate, object/value, unit, scope, valid_from/to, assertion state, provenance refs |
| outbox | event ID, aggregate revision, status, no raw data |
| audit | actor/service, reason code, target IDs, timestamp, versions, trace ID; no raw answer/prompt |

Graph predicates: PROCESS_COLLECTS_CATEGORY, PROCESS_HAS_PURPOSE, PROCESS_USES_SYSTEM, PROCESS_SHARES_WITH, PROCESS_HAS_CONTROL, PROCESS_RETAINS_FOR, PROCESS_TRANSFERS_TO, PROCESS_OWNED_BY. Validate allowed subject/object types and controlled vocabulary; model extracted edges are UNVERIFIED until rule/SME checks. Preserve reported/planned/implemented status and conflicting values separately. Compare only within same process, scope, effective time; do not infer deletion from missing input. Graph traversal enforces ACL on every contributing provenance record (not just root node). If one source forbidden omit edge unless independently supported by authorized evidence. Avoid graph nodes for individual employees by default.

Example query: list affected systems for process HR onboarding and controls with evidence, current approved version; join edges and provenance with authorized evidence IDs. Never infer compliance from control presence. Store graph in relational tables initially; graph DB later only if traversal benchmark warrants.

Lifecycle: tombstone canonical evidence first, increment ACL epoch, cancel/mark stale jobs and suggestions, async purge Solr, object versions, graph unsupported edges, caches, worker temp artifacts and dataset references; reconcile purge receipts. Backups expire under approved schedule, restored snapshots reapply deletion ledger before access. Legal hold restricts access and records exception, never silent purge. Audit metadata retention approved separately.
