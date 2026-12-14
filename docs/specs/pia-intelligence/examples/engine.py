"""Pure deterministic baseline. Synthetic local examples only; no auth server or LLM."""
from dataclasses import dataclass
from typing import Literal
import re

@dataclass(frozen=True)
class Principal:
    tenant: str
    subject: str
    assessments: frozenset[str]

@dataclass(frozen=True)
class Span:
    tenant: str
    assessment: str
    chunk_id: str
    text: str
    grants: frozenset[str]
    epoch: int
    active: bool = True

@dataclass(frozen=True)
class Fact:
    facet: str
    value: str
    span: Span
    start: int
    end: int

def authorized(p, s, assessment, epoch):
    return (s.active and p.tenant == s.tenant and assessment == s.assessment
            and assessment in p.assessments and p.subject in s.grants and s.epoch == epoch)

# Baseline rules deliberately limited to documented synthetic controlled phrases.
PATTERNS = {
    "retention": r"\b\d{1,2} years? after termination\b",
    "disposal": r"\bsecure deletion\b",
    "encryption": r"\b(?:not encrypted at rest|encrypted at rest)\b",
    "identity": r"\bgovernment identifier\b",
    "financial": r"\bbank account details\b",
}
def extract(span):
    for facet, pattern in PATTERNS.items():
        for m in re.finditer(pattern, span.text, re.I):
            yield Fact(facet, m.group().lower(), span, m.start(), m.end())

def suggest(p, assessment, epoch, spans, facets, kind):
    if assessment not in p.assessments:
        raise PermissionError("not found")
    if not facets or any(f not in PATTERNS for f in facets):
        raise ValueError("unknown facet")
    facts = [f for s in spans if authorized(p,s,assessment,epoch)
             for f in extract(s) if f.facet in facets]
    grouped = {k: [f for f in facts if f.facet == k] for k in facets}
    conflicts = [k for k, fs in grouped.items() if len({f.value for f in fs}) > 1]
    missing = [k for k, fs in grouped.items() if not fs]
    citations = [{"chunk_id": f.span.chunk_id, "start": f.start, "end": f.end,
                  "facet": f.facet} for f in facts]
    answer = None
    if conflicts:
        status = "CONFLICT"
    elif missing:
        status = "PARTIAL" if facts else "INSUFFICIENT"
    else:
        status = "SUPPORTED"
        values = {k: fs[0].value for k,fs in grouped.items()}
        if kind == "BOOLEAN" and facets == ["encryption"]:
            answer = values["encryption"] == "encrypted at rest"
        elif kind == "FREE_TEXT":
            answer = "; ".join(values.values())
        elif kind == "SINGLE_CHOICE" and len(values) == 1:
            answer = next(iter(values))
        elif kind == "MULTI_CHOICE":
            answer = list(values)
        else:
            raise ValueError("unsupported schema")
    return {"status":status,"answer":answer,"citations":citations,
            "missing":missing,"conflicts":conflicts,"confidence":None,"requires_review":True}

def review(result, action, revision, expected, *, assigned, evidence_current):
    if not assigned:
        raise PermissionError("not found")
    if revision != expected or not evidence_current:
        raise ValueError("stale")
    if action == "REJECT":
        return {"state":"REJECTED","draft_complete":False}
    if action != "ACCEPT" or result["status"] != "SUPPORTED" or result["answer"] is None:
        raise ValueError("manual resolution required")
    return {"state":"ACCEPTED","draft_complete":True,"submitted":False}

def mapping(old, new):
    # Curated control IDs plus exact response schema and intent are needed.
    if old["control"] != new["control"]:
        return "CURATOR_REVIEW"
    return "EQUIVALENT" if all(old[k]==new[k] for k in ("intent","kind","options","scope")) else "PARTIAL"

def compare_facts(old, new, confirmed_removed=frozenset()):
    return {k: ("ADDED" if k not in old else
                ("CONFIRMED_REMOVED" if k in confirmed_removed else "NOT_OBSERVED") if k not in new else
                "CHANGED" if old[k]!=new[k] else "UNCHANGED")
            for k in sorted(old.keys() | new.keys())}
