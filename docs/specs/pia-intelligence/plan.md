# Delivery plan and owner gates
Week estimates conditional on existing contracts and SME access; no committed delivery date.
| Sprint | Team | Deliverable and exit |
|---|---|---|
| 0 (1–2w) | Architect, product, security, privacy SME | sign decision ledger, approved data taxonomy and auth/retention, 20 representative assessments, API discovery |
| 1 (2w) | backend/platform | auth adapter, canonical data/RLS, outbox, quarantine, parsing provenance, test fixtures |
| 2 (2w) | ML/search | Solr ACL-prefilter BM25/vector, baseline retrieval evaluation, template metadata |
| 3 (2w) | ML/backend | NLI/QA/options and rules, confidence unknown until validation, graph facts |
| 4 (2w) | ML/PIA frontend | history mapping, RoPA/CDD, process comparison and review UX |
| 5 (2w) | QA/SME/security | holdout, calibrated confidence, E2E strictly without LLM, audit/purge, concurrency/load |
| 6 optional (2–4w) | security/ML/platform | isolated firewall and optional private inference, threat tests, independent approval |
Dependencies: SME labeler plus reviewer, product template registry, integration owners, infra and security capacity. Prioritize vertical slice before neural fine-tuning. Proposed staffing two ML, two backend, one frontend, one QA, shared DevOps and SME. If datasets unavailable ship manual/lexical only, do not claim model accuracy. No LLM work blocks strict release.
