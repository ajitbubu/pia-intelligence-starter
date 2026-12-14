"""Conservative controlled-sentence baseline, not an open-domain extraction model.
Full-line matches avoid accepting arbitrary embedded or negated substrings.
"""
from dataclasses import dataclass
import re
from app.domain import Evidence, Citation

@dataclass(frozen=True)
class Fact:
    facet: str
    value: str | bool
    citation: Citation

# One fact per line. Unknown/conditional prose abstains.
PATTERNS = (
    ("encryption",r"Employee records are (not )?encrypted at rest\.",lambda m:not bool(m[1])),
    ("transfer",r"Employee records are (not )?transferred internationally\.",lambda m:not bool(m[1])),
    ("retention",r"Employee records are retained for ([1-9][0-9]?) years? after termination\.",lambda m:f"{m[1]} years after termination"),
    ("disposal",r"Employee records are disposed of by (secure deletion|physical destruction)\.",lambda m:m[1].lower()),
    ("categories",r"Employee data category: (IDENTITY|FINANCIAL|CONTACT)\.",lambda m:m[1].upper()),
    ("storage",r"Primary employee record system: (HRMS|PAYROLL)\.",lambda m:m[1].upper()),
    ("purpose",r"Processing purpose: (Employment administration|Payroll administration)\.",lambda m:m[1].lower()),
    ("vendor",r"Processing vendor: (Internal HR|Payroll provider)\.",lambda m:m[1].lower()),
)

def extract(evidence: Evidence):
    offset=0
    for line in evidence.text.splitlines(keepends=True):
        content=line.rstrip("\r\n")
        for facet,pattern,convert in PATTERNS:
            m=re.fullmatch(pattern,content,flags=re.IGNORECASE)
            if m:
                yield Fact(facet,convert(m),Citation(evidence_id=evidence.id,start=offset,
                      end=offset+len(content),facet=facet,source=evidence.source))
        offset+=len(line)
