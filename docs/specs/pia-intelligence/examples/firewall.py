"""Reference allowlist gate: LLM sees typed facts, never arbitrary evidence text."""
from dataclasses import dataclass
from typing import Callable

@dataclass(frozen=True)
class Policy:
    enabled: bool = False
    task: str = ""
    version: int = 0

def payload(policy, live_version, facts, *, verified, conflict, authorized,
            classification, scan: Callable[[dict],bool]):
    if (not policy.enabled or policy.version != live_version or
            policy.task != "RETENTION_SUMMARY" or not verified or conflict or
            not authorized or classification != "APPROVED_INTERNAL"):
        return None
    # Exact schema, no source strings, IDs, metadata or user question.
    if set(facts) != {"retention_years","trigger"}:
        return None
    if (type(facts["retention_years"]) is not int or not 1 <= facts["retention_years"] <= 10
            or facts["trigger"] not in ("TERMINATION","CONTRACT_END")):
        return None
    candidate = {"task":"RETENTION_SUMMARY","facts":dict(facts)}
    try:
        return candidate if scan(candidate) is True else None
    except Exception:
        return None

def validated_output(output, approved, scan):
    if approved is None or not isinstance(output,dict) or set(output) != {"style","order"}:
        return None
    order=output["order"]
    if output["style"] != "CONCISE" or not isinstance(order,list) or order != ["retention_years","trigger"]:
        return None
    try:
        if scan(output) is not True:
            return None
    except Exception:
        return None
    # Local deterministic rendering; model cannot add claims.
    f=approved["facts"]
    return f'{f["retention_years"]} years after {f["trigger"].lower().replace("_"," ")}'
