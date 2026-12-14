from dataclasses import dataclass, field
from enum import Enum
from uuid import uuid4
from typing import Literal, Annotated
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, StrictBool, StrictStr

Id = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_-]{1,64}$")]
Answer = StrictBool | StrictStr | list[StrictStr]

class DTO(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

class Source(str, Enum):
    CURRENT = "CURRENT"
    HISTORICAL = "HISTORICAL"
    ROPA = "ROPA"

class EvidenceInput(DTO):
    title: str = Field(min_length=1,max_length=100)
    text: str = Field(min_length=1,max_length=12000)
    source: Literal["CURRENT","HISTORICAL","ROPA"] = "CURRENT"

class ReviewInput(DTO):
    action: Literal["ACCEPT","EDIT","REJECT"]
    expected_revision: int = Field(ge=1)
    edited_answer: Answer | None = None
    reason: str | None = Field(default=None,max_length=500)

class AnalysisInput(DTO):
    expected_revision: int = Field(ge=1)

class Citation(DTO):
    evidence_id: Id
    start: int
    end: int
    facet: str
    source: str

class Suggestion(DTO):
    id: Id
    question_id: Id
    status: Literal["SUPPORTED","PARTIAL","CONFLICT","INSUFFICIENT"]
    answer: Answer | None
    missing: list[str]
    conflicts: list[str]
    citations: list[Citation]
    unknown_options: list[str] = Field(default_factory=list)
    confidence: float | None = None
    assessment_revision: int
    revision: int = 1
    review_state: Literal["PENDING","ACCEPTED","EDITED","REJECTED"] = "PENDING"
    reviewed_answer: Answer | None = None
    requires_human_review: Literal[True] = True

@dataclass(frozen=True)
class Principal:
    tenant: str
    actor: str
    assigned: frozenset[str]

@dataclass(frozen=True)
class Evidence:
    id: str
    tenant: str
    assessment_id: str
    owner: str
    title: str
    text: str
    source: str
    digest: str

@dataclass(frozen=True)
class Question:
    id: str
    control: str
    prompt: str
    kind: Literal["BOOLEAN","SINGLE_CHOICE","MULTI_CHOICE","FREE_TEXT"]
    facets: tuple[str,...]
    options: tuple[str,...] = ()

@dataclass
class Assessment:
    id: str
    tenant: str
    owner: str
    revision: int = 1
    evidence: dict[str,Evidence] = field(default_factory=dict)
    suggestions: dict[str,Suggestion] = field(default_factory=dict)
    review_reasons: dict[str,str] = field(default_factory=dict)

def new_id():
    return uuid4().hex
