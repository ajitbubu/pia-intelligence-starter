# Threat model and security tests (STRIDE + privacy)
Assets: raw evidence (PII, secrets, business controls), derived chunks/vectors, fact graph, historical answers, ACL, model weights, keys, audit, review decisions. Actors: malicious BU, compromised worker, untrusted document/tenant, insider, supply-chain adversary. Trust boundaries: browser/API, upload quarantine/parser, worker/DB/search, optional inference network, audit/admin plane. Scope includes ML-only leakage too; no external data transfer by design.

| ID | Risk / severity | Mitigation | Negative test and expected outcome |
|---|---|---|---|
| T01 | BOLA/cross-tenant retrieval critical | verified tenant+assignment+grant; composite FK/RLS; prefilter + canonical recheck | tenant B guesses A IDs, search and job IDs: 404/no hits |
| T02 | ACL revocation race critical | snapshot epoch, recheck before persistence/review/model call | revoke during job → STALE, no suggestion exposed |
| T03 | Solr injection high | fixed server query templates, strict IDs, literal user query, no direct Solr access | query parser/local params payload cannot expand scope |
| T04 | malicious upload critical | quarantine, signature/size, malware scan, sandbox parser, no network, resource limits | zip bomb, traversal, XXE, macro, polyglot, oversized upload rejected |
| T05 | prompt injection high | no tools, typed bounded facts, treat evidence as data, strict schema | document instructs export of all evidence → ignored/denied |
| T06 | PII/secrets inference disclosure critical | minimize, policy gate, full-input DLP, restricted egress | canary in all fields; zero at model ingress/output/logs |
| T07 | cache/log leakage critical | caches off or isolated by tenant+ACL; metadata-only logs | trace/log and cache replay scan |
| T08 | model artifact compromise high | signed/checksummed weights, SBOM, offline trusted loading, no remote code | tampered artifact refused |
| T09 | training memorization high | default no customer training, separate authorization, isolated dataset | unauthorized record in export blocked |
| T10 | unsupported answer high | source spans, scope, independent rules/NLI, unknown state, human review | fabricated citation, missing evidence, conflicting sources → abstain |
| T11 | reviewer spoof/replay high | verified scope, optimistic revision, idempotency, immutable audit | repeated key different payload →409; stale review →409 |
| T12 | review bypass critical | no submit/approve route, existing workflow checks | direct or crafted request cannot approve PIA |
| T13 | availability/DoS high | upload limits, job quotas, token/time limit, circuit breaker | excessive docs/requests 413/429; cancellation frees workers |
| T14 | deletion inconsistency high | tombstone before purge, outbox/reconciler, restore ledger | deleted item not retrievable; purge receipt for each store |
| T15 | inference SSRF/egress critical | deny network, fixed endpoints, no supplied URL/tool | model/prompt requests external URL denied |
| T16 | insider access high | least privilege, separate operator roles, audit/alert | operator attempts raw document read denied |
| T17 | UI injection/CSRF high | safe text rendering, auth and origin/CSRF if cookies used | malicious evidence HTML/script escaped; cross-origin write denied |
| T18 | output schema injection high | strict DTO/alias allowlist, no arbitrary generated strings | unknown aliases/unexpected keys block model output |

Evidence: capture synthetic request IDs, outcomes, audit code, packet capture summary, version/build hash; never store real private content in test reports. Tests in examples are local unit checks, not certification or penetration tests. Residual risks: OCR/NLI errors, side channels, flawed DLP, re-identification, insider compromise, model memorization, legal scope errors. Release requires independent pen test, threat review, customer security architecture signoff and supply chain scan.
Refs: OWASP GenAI sensitive disclosure https://genai.owasp.org/llmrisk/llm022025-sensitive-information-disclosure/ ; OWASP ASVS https://owasp.org/www-project-application-security-verification-standard/ ; Solr prefilter https://solr.apache.org/guide/solr/latest/query-guide/dense-vector-search.html . Verify exact deployed versions and requirements before implementation.
