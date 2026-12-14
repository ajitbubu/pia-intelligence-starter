"""Proposed ports. Implement only after actual Data Safeguard integration contracts."""
from typing import Protocol
from app.domain import Evidence,Principal

class EvidenceSource(Protocol):
    def fetch_authorized(self, principal: Principal, assessment_id: str, revision: str) -> list[Evidence]: ...

class DraftPIAWriter(Protocol):
    def save_reviewed_draft(self, principal: Principal, assessment_id: str,
                            question_id: str, answer, expected_revision: str) -> str: ...
# No default adapter and no submission or approval operation.
