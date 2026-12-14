# Model development and inference
## Model inventory (candidates, no weights bundled)
| Stage | Baseline | Candidate upgrade | Output / evaluation |
|---|---|---|---|
| Extraction | structured parsers + regex | Docling/PaddleOCR | spans, page/table coords; field F1/OCR CER |
| Document classification | TF-IDF + linear SVM | encoder classifier | type/probability; macro F1 |
| Entity extraction | spaCy patterns | trained spaCy NER / GLiNER | spans/types; strict span F1 |
| Relationship extraction | controlled patterns | encoder pair classification | subject/predicate/object, scope; edge F1 |
| Retrieval | Solr BM25 | BGE-M3 1024-dense + cross encoder | ranked IDs; Recall@10, MRR |
| Question intent | curated control ID | TF-IDF + logistic regression | intent, facets; macro F1 |
| Binary/choice | supported facts/rules | DeBERTa/RoBERTa NLI | entailment/contradiction/neutral; class F1 |
| Span QA | controlled slots | SQuAD2-style encoder with no-answer | exact spans; EM/F1 and no-answer recall |
| Historical mapping | stable control ID + exact schema | cosine similarity + pair classifier | exact/partial/split/merge/new/removed |
| Confidence | unavailable until labels | logistic/XGBoost + held-out calibration | predicted supported correctness, Brier/ECE |
| Free text | fixed rendering templates | optional isolated LLM for phrasing | factual coverage/unsupported claim rate |

All neural candidates are task-specific encoders except optional LLM. Verify model card, weights license, training origin, language coverage, local inference API, checksum and security before promotion. Start with lexical/rules for evaluation comparison; no dynamic remote code or runtime download. Avoid using pretrained NLI labels by numeric position; map id2label explicitly and reject unknown labels.

## Train and serve
1. Freeze template/control taxonomy and golden examples (training-dataset.md). Use source scope/date/version labels.
2. Build baseline classifiers using TF-IDF with word and character n-grams, class weights, validation split by lineage. Persist signed trusted artifacts; never deserialize user-supplied model artifacts. Export approved format with checksum; training runtime separated from inference.
3. Fine-tune embeddings only if recall insufficient; question–positive–hard negative triplets from same control/different process/time; contrastive loss. Reranker uses query/chunk binary relevance labels; hard negatives from retrieval. Measure separate recall and ranking improvements; reindex all vectors using versioned collection on embedding changes.
4. NLI: label evidence premise and curated positive hypothesis; ENTAILS, CONTRADICTS, NEUTRAL. Include negation, temporal scope, planned vs actual, generic policy vs actual control, ambiguous answer, different process. Fine-tune cross-entropy with balanced class sampling; measure per class recall and calibrate logits on disjoint validation. Multiple evidence spans independently scored; contradictions not averaged away.
5. Extractive QA: use tokenizer offset mapping, question/context pair truncating context with stride; start/end token labels; impossible questions map CLS/no-answer score. At inference restrict to context tokens and max span length, compute no-answer margin, preserve exact original offsets and normalize units only after validation. A multi-facet question uses separate span requests; do not fabricate synthesis.
6. Multi-label selections: one-vs-rest per option using curated evidence hypothesis and NLI; return supported option IDs, explicit contradicted IDs, unknown IDs; for single choice require one supported option and no unresolved ambiguity. Check dependencies and schema.
7. Historical mapper: stable semantic control ID and equivalent scope/type/options first; otherwise retrieve candidate questions, pair-classifier exact/equivalent/partial/unrelated; curator approves mapping, especially split/merge. Never silently migrate values across option revisions. Source evidence revalidated.
8. Process graph: extract edges with source, version, valid time, scope, certainty and state (planned/observed/policy); compare canonical entities and qualifiers; mark ADDED/CHANGED/NOT_OBSERVED/CONFIRMED_REMOVED only if affirmative removal evidence. No automatic RoPA overwrite.
9. Calibrate correctness model: feature vector retrieval/rerank, NLI support, QA margin, completeness, source quality/date, agreement, OCR quality, mapping type, answer type. Target: independently verified answer correct, in-scope and fully cited. Train logistic baseline and optional XGBoost; calibration on distinct split using sigmoid/isotonic if enough examples; untouched test by lineage. Compare Brier, ECE, reliability bins, accuracy/coverage by status/domain/type. Confidence null until approved calibration; never LLM self-score.
10. Register artifact manifest: task, hash, license, input schema, label map, dataset version, metrics/slices, thresholds, dependency lock, approved by, rollback revision. Shadow performance on consented local traffic without raw logs, controlled promotion. Retest after model or template updates.

## Inference decision policy
Strong support per facet + valid provenance + no unresolved conflict → SUPPORTED. Missing subset → PARTIAL; mutually incompatible verified scoped sources → CONFLICT; no supporting/contradicting evidence → INSUFFICIENT. NLI neutral never maps to No. For boolean No require explicit contradiction of the positive proposition within matching scope. For contradictory historical/current evidence select authoritative newer value only if curated precedence rule establishes scope and effective version, keep prior divergence metadata. Default unresolved conflicts block accept. Proposed support threshold 0.90 and contradiction 0.85 are model decision thresholds, not calibrated probabilities; tune per label against evaluation. Low confidence is not a reason to call LLM. Human review always required.

## Pseudocode
authorize → snapshot → applicable questions → ACL retrieval → evidence scope match → type-specific infer → per-facet citation check → conflict rule → typed assembly → confidence (or null) → persist immutable suggestion → BU review.
Use examples/model_adapters.py for local encoder interfaces, examples/train_confidence.py for training illustration, examples/engine.py for runnable baseline. Model adapters are not integrated into demo and need approved local artifacts; no production performance claims.
