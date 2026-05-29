from __future__ import annotations
from operator import add
from typing import Annotated, Literal, TypedDict

Effect = Literal[
    "READ_REPO", "WRITE_PATCH", "RUN_TESTS", "BUILD_ARTIFACT", "NETWORK_CALL",
    "SEND_NOTIFICATION", "CREATE_PR", "MERGE", "DEPLOY", "READ_SECRETS",
]
Decision = Literal["ALLOW", "DENY", "REQUIRE_HUMAN", "NEED_MORE_EVIDENCE"]

class GovState(TypedDict, total=False):
    intent: str
    agent: str
    proposal: dict
    effects: list[str]
    risk_score: float
    cumulative_effects: Annotated[list[str], add]
    decision: Decision | None
    deh_evidence: dict | None
    budget: dict
    audit_log: Annotated[list[dict], add]
    evidence_rounds: int
