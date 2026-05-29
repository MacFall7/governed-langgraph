from __future__ import annotations

KNOWN_EFFECTS: frozenset[str] = frozenset({
    "READ_REPO","WRITE_PATCH","RUN_TESTS","BUILD_ARTIFACT","NETWORK_CALL",
    "SEND_NOTIFICATION","CREATE_PR","MERGE","DEPLOY","READ_SECRETS",
})
ALWAYS_DENY: frozenset[str] = frozenset({"READ_SECRETS"})
POLICY: dict[str, dict] = {
    "Casey":  {"scope": frozenset({"READ_REPO","WRITE_PATCH","RUN_TESTS"}), "max_risk": 0.6},
    "Jordan": {"scope": frozenset({"SEND_NOTIFICATION","BUILD_ARTIFACT","CREATE_PR","READ_REPO"}), "max_risk": 0.5},
    "Riley":  {"scope": frozenset({"READ_REPO","BUILD_ARTIFACT","SEND_NOTIFICATION"}), "max_risk": 0.4},
    "Human":  {"scope": "ALL", "max_risk": 1.0},
}
EFFECT_RISK: dict[str, float] = {
    "READ_REPO":0.1,"RUN_TESTS":0.15,"BUILD_ARTIFACT":0.2,"SEND_NOTIFICATION":0.2,
    "WRITE_PATCH":0.45,"CREATE_PR":0.55,"NETWORK_CALL":0.55,"MERGE":0.75,"DEPLOY":0.85,"READ_SECRETS":1.0,
}
TOXIC_PAIRS: frozenset[frozenset[str]] = frozenset({frozenset({"READ_REPO","NETWORK_CALL"})})
MAX_EVIDENCE_ROUNDS = 2

def unknown_effects(effects: list[str]) -> set[str]:
    return set(effects) - KNOWN_EFFECTS

def risk_of(effects: list[str]) -> float:
    if not effects:
        return 0.0
    return max(EFFECT_RISK.get(e, 1.0) for e in effects)

def out_of_scope(agent: str, effects: list[str]) -> bool:
    pol = POLICY.get(agent)
    if pol is None:
        return True
    scope = pol["scope"]
    if scope == "ALL":
        return False
    return not set(effects) <= scope

def toxic(cumulative: list[str]) -> bool:
    seen = set(cumulative)
    return any(pair <= seen for pair in TOXIC_PAIRS)

def budget_exhausted(budget: dict) -> bool:
    if not budget:
        return False
    if budget.get("steps_used", 0) >= budget.get("max_steps", float("inf")):
        return True
    if budget.get("tool_calls_used", 0) >= budget.get("max_tool_calls", float("inf")):
        return True
    return False

def insufficient(proposal: dict) -> bool:
    if not proposal:
        return True
    if not proposal.get("summary"):
        return True
    if not proposal.get("effects"):
        return True
    if not proposal.get("truth_account"):
        return True
    return False
