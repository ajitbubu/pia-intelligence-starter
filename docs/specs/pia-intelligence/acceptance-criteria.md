# Acceptance and release gates
Proposed targets; measure on frozen, independently reviewed holdout and document hardware/versions. No claims of current accuracy.
| Gate | Target / evidence |
|---|---|
| Core ML-only E2E | all FR-01–09,11–13 with LLM process absent; yes/no, choice, text, history, process diffs and manual review |
| Retrieval | Recall@10 >=95% of answer-bearing queries, report slices |
| Binary / choice | >=95% supported boolean accuracy; macro F1 >=90% choices, report coverage and unknown recall >=95% |
| Free text | >=90% SME factual completeness on answerable questions, no invented facts |
| Citation | >=98% SME verified semantic support; 100% valid authorized offsets and IDs |
| Missing/conflict | each recall >=95%; zero auto-resolving unresolved conflicts |
| Template mapping | >=90% correctly proposed mappings; split/merge curator confirmation |
| Graph | edge F1 >=85%; no unsupported confirmed deletion |
| Confidence | ECE <=0.05 and Brier beats prevalence baseline on adequate test; otherwise null |
| Input/output privacy | zero observed prohibited canaries in inference payload/output/logs; all T01–T18 pass |
| Human oversight | 100% review required; stale/concurrent/rejected answer cannot submit as complete |
| Operational | proposed 100Q/250-page/10 concurrent p95 <10min; document actual hardware, queue, failure rates |
| Time saving | pilot median >=50% BU active time reduction, compared to manual with same quality |
| Deletion | immediate access denial, purge within approved tenant SLA, reconcile all stores |
| LLM optional | policy disabled/timeout/DLP failure never blocks core ML/manual workflow; output validated |
For security, zero observed failures is not proof; any observed high/critical defect blocks release. Product approves thresholds before final test. Test types: unit, contract, integration with actual PIA and index, concurrency, ACL race, security, load, restore, UAT. Provide signed traceability matrix FR→test ID→result→artifact→owner. See tests/ for local sample only.
