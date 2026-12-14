# Implementation backlog
Each item requires code review, negative tests, traceability and no secrets.
| ID | Story / implementation | Depends | Done when |
|---|---|---|---|
| PIA-001 | Discover existing PIA/RoPA/CDD API and SSO claims, agree authorization and retention | — | approved integration contract |
| 002 | Schema migration and RLS/service grants | 001 | composite FK + cross-tenant tests |
| 003 | Evidence quarantine and streaming ingestion | 002 | malicious uploads blocked |
| 004 | Local OCR/parser + span provenance | 003 | page/table offset fixtures |
| 005 | Versioned templates, options, applicability rules | 001 | conditional Q and unknown state tests |
| 006 | Solr schema/index outbox, ACL filter and reconciliation | 002,004 | no stale/unauthorized result |
| 007 | Baseline BM25, encoder embeddings, RRF/rerank | 006 | holdout retrieval report |
| 008 | Question router and curated hypotheses | 005 | type/intent coverage |
| 009 | NLI train/evaluate and contradiction gates | 007,008 | per-label eval, no neutral→No |
| 010 | Extractive QA with span/no answer | 007,008 | no fabricated offsets |
| 011 | Option classifiers/typed rule assembly | 009,010 | valid IDs and missing facets |
| 012 | Historical mapping and curator UI | 005,007 | split/merge tests |
| 013 | RoPA/CDD connectors/fact extraction | 001,004 | scoped snapshot provenance |
| 014 | Graph comparison and change UI | 013 | not observed != removed |
| 015 | Calibrated confidence train/registry | 009–014 | independent calibration or null |
| 016 | Suggestion API, job polling, cancellation | 002,011 | stale/idempotency tests |
| 017 | BU review and existing PIA draft integration | 016 | no automatic submit, reject incomplete |
| 018 | Purge lifecycle, restore deletion ledger | 002,006 | tombstone + purge receipt |
| 019 | Security tests T01–18, SBOM and penetration review | 003–018 | no high/critical open |
| 020 | Strict E2E, load and UAT | 019 | acceptance gates |
| 021 | Optional tenant policy and firewall | 020 | fail closed on all malformed/denied cases |
| 022 | Optional inference deployment | 021 | network/DLP canary evidence, independent rollout |
