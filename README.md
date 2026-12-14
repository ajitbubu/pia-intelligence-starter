# Data Safeguard PIA Intelligence Engine — Python starter
Version 0.1.0 | runnable synthetic ML-first vertical slice. No generative LLM, network model API or model weights required. Separate from previously delivered design ZIP; no existing GitHub source accessed or modified.

## Run
Python 3.12, virtual environment, approved internal Python package index.
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m scripts.demo
```
Windows: activate .venv\Scripts\activate instead. Dependencies reflect observed local environment pins; verify availability and vulnerability/compatibility in target CI. No hash lock or verified base-image digest supplied. No runtime weights downloaded.

Run local HTTP service: `python -m scripts.run_local`. It binds to loopback, generates random temporary demo token, prints it to the local terminal, and disables request access logs. Do not paste token into chat or commit it. Use only synthetic examples; credentials and repository are demo-only. For API requests set shell variable TOKEN to the printed token without placing it directly in history (e.g. bash read -rs TOKEN).
```bash
curl -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8000/v1/assessments/hr
curl -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
 -d '{"title":"synthetic policy","source":"CURRENT","text":"Employee records are encrypted at rest."}' \
 http://127.0.0.1:8000/v1/assessments/hr/evidence
curl -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
 -d '{"expected_revision":2}' http://127.0.0.1:8000/v1/assessments/hr/analyze
```
Revision 2 assumes one evidence addition to fresh demo. Retrieve assessment revision before analyzing. Review using returned suggestion ID and revision; see docs/api.md. No approval or submit endpoint. Data ephemeral; process restart clears everything. No raw document upload: text is submitted as bounded JSON. Do not expose this demo beyond loopback.

Docker: `docker compose up --build --abort-on-container-exit` runs the synthetic workflow without network after build. Building pulls dependencies from approved index; Docker was unavailable for local verification. No LLM service included.

## Implemented vertical slice
Two synthetic tenants share an assessment ID but have distinct principals and evidence stores. API checks assignment and tenant ownership, strict input validation, bounded JSON request sizes and evidence counts, generic error messages, stale revision controls and scoped review. Evidence IDs generated server-side, SHA-256 digest, metadata-only in-memory audit. Evidence deletion invalidates suggestions; restart is ephemeral. Retrieval is real statistical NLP (TF-IDF cosine rank), scoped documents only. Typed rule extraction accepts only controlled exact sentences. It supports positive and explicit negative binary answers, single choice, documented positive multi-choice with unknown options, and evidence-backed free text. Old/ROPA evidence is contextual only; it cannot prove current operational facts. Current/historical differing values block acceptance. Manual edits/rejections recorded as manual, no submission. Citations have exact character offsets; no confidence claim until calibrated.
Demo fixtures exercise encryption, categories, storage change, retention conflict, missing international transfer, historical template matching, process changes. The optional LLM router always refuses calls. Privacy firewall illustrates allowlisting typed facts and fail-closed scanning; there is no provider or real DLP service.

## Layout
app/api/http.py, app/domain.py, app/security/auth.py, app/repositories/memory.py, app/orchestration/service.py form the API and workflow. app/intelligence contains curated template, TF-IDF retrieval, strict fact extraction, deterministic answer inference and process comparison. local_models.py defines optional local-only encoder NLI, span QA, embeddings; not loaded or tested. solr_queries.py builds scoped candidate query parameters; no live search client. app/integrations/ports.py declares integration ports. training/train_confidence.py illustrates logistic/XGBoost calibration using separate lineage splits. infrastructure/solr contains sample schema commands. docs/specs/pia-intelligence contains the earlier design requirements, not claims of implemented capabilities. 

## Delivery roadmap
Track phase progress, task ownership, dependencies and release gates in [TODO.md](TODO.md).

## Next development steps and production blockers
1. Approve existing PIA/SSO tenant+BU+resource contracts, retention, KMS, audit and operational requirements. Replace temporary tokens and memory repository with verified OIDC principal, canonical DB/RLS, grants, versioned evidence and durable jobs. Never expose demo mode to customers.
2. Integrate quarantined document parsing/OCR, authorized historical/RoPA/CDD snapshots, versioned template registry, and real Solr search with prefilter + canonical reauthorization. Actual source scope and dates required.
3. Benchmarks with curated independent labeled samples; integrate approved NLI/QA/embedding models, validate model checksums and licenses, freeze held-out groups; calibrate confidence before displaying probabilities. This prototype does not train models on customer data.
4. Integrate existing PIA draft review (not auto approval), transaction/audit, deletion across stores, worker/queue, network isolation, independent security and load test. Add versioned contract and repeat all security gates.
5. Optional private LLM only if approved and demonstrated gap, isolated runtime and complete firewall testing. No external inference.
See SECURITY.md and docs/validation.md. All production claims remain unverified.
