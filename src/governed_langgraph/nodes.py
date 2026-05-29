from __future__ import annotations
import hashlib
import json
from langgraph.types import Command, interrupt
from .policy import (ALWAYS_DENY, MAX_EVIDENCE_ROUNDS, budget_exhausted, insufficient,
    out_of_scope, risk_of, toxic, unknown_effects)

def _receipt_hash(intent: str, agent: str, effects: list[str]) -> str:
    payload = json.dumps({"intent": intent, "agent": agent, "effects": sorted(effects)}, sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()[:16]

def propose(state: dict) -> dict:
    rounds = state.get("evidence_rounds", 0)
    intent = state.get("intent", "")
    agent = state.get("agent", "Human")
    effects = list(state.get("effects", []))
    if rounds >= 1 and not effects:
        effects = ["READ_REPO"]
    summary = (f"{agent} proposes to handle intent: {intent!r}" if intent else f"{agent} proposes work")
    truth_account = (f"Effects {sorted(effects)} are the minimal set required; risk and scope are declared for governance." if effects else "")
    proposal = {"summary": summary if effects else "", "effects": effects, "truth_account": truth_account}
    return {"agent": agent, "effects": effects, "proposal": proposal, "risk_score": risk_of(effects),
        "deh_evidence": {"claimed": _receipt_hash(intent, agent, effects)}, "evidence_rounds": rounds + 1,
        "audit_log": [{"phase": "propose", "agent": agent, "effects": sorted(effects), "round": rounds + 1}]}

def govern(state: dict) -> dict:
    effects = list(state.get("effects", []))
    agent = state.get("agent", "Human")
    proposal = state.get("proposal", {})
    cumulative = list(state.get("cumulative_effects", [])) + effects
    unknown = unknown_effects(effects)
    if unknown:
        decision = "DENY"
        reason = f"unknown effects fail closed: {sorted(unknown)}"
    elif set(effects) & ALWAYS_DENY:
        decision = "DENY"
        reason = "request includes an always-deny effect (READ_SECRETS)"
    elif out_of_scope(agent, effects):
        decision = "DENY"
        reason = f"{agent} requested effects outside its scope"
    elif budget_exhausted(state.get("budget", {})):
        decision = "DENY"
        reason = "autonomy budget exhausted"
    elif state.get("risk_score", 0.0) > _max_risk(agent):
        decision = "REQUIRE_HUMAN"
        reason = f"risk {state.get('risk_score')} exceeds {agent} ceiling {_max_risk(agent)}"
    elif toxic(cumulative):
        decision = "REQUIRE_HUMAN"
        reason = "toxic session topology detected (e.g. READ_REPO then NETWORK_CALL)"
    elif insufficient(proposal) and state.get("evidence_rounds", 0) < MAX_EVIDENCE_ROUNDS:
        decision = "NEED_MORE_EVIDENCE"
        reason = "proposal missing summary/effects/truth_account"
    elif insufficient(proposal):
        decision = "DENY"
        reason = "proposal still insufficient after evidence rounds"
    else:
        decision = "ALLOW"
        reason = "within scope, under risk ceiling, sufficient evidence"
    return {"decision": decision, "cumulative_effects": effects,
        "audit_log": [{"phase": "govern", "decision": decision, "reason": reason}]}

def _max_risk(agent: str) -> float:
    from .policy import POLICY
    pol = POLICY.get(agent)
    return pol["max_risk"] if pol else 0.0

def human_gate(state: dict) -> Command:
    answer = interrupt({"challenge": "approve this proposal?", "proposal": state.get("proposal"), "risk_score": state.get("risk_score")})
    approved = str(answer).strip().lower() in {"approve", "approved", "yes", "y"}
    return Command(goto="execute" if approved else "__end__",
        update={"decision": "ALLOW" if approved else "DENY",
            "audit_log": [{"phase": "human", "result": "approve" if approved else "reject"}]})

def execute(state: dict) -> dict:
    claimed = (state.get("deh_evidence") or {}).get("claimed")
    recomputed = _receipt_hash(state.get("intent", ""), state.get("agent", "Human"), list(state.get("effects", [])))
    verified = claimed == recomputed
    return {"deh_evidence": {"claimed": claimed, "recomputed": recomputed, "verified": verified},
        "audit_log": [{"phase": "execute", "status": "completed", "verified": verified}]}
