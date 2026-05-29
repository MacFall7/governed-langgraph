from __future__ import annotations
from langgraph.graph import END
from governed_langgraph.graph import route

def test_route_allow_to_execute():
    assert route({"decision": "ALLOW"}) == "execute"

def test_route_require_human_to_gate():
    assert route({"decision": "REQUIRE_HUMAN"}) == "human_gate"

def test_route_need_more_evidence_loops():
    assert route({"decision": "NEED_MORE_EVIDENCE"}) == "propose"

def test_route_deny_to_end():
    assert route({"decision": "DENY"}) == END

def test_unknown_decision_fails_to_end():
    assert route({"decision": None}) == END
    assert route({}) == END

def test_evidence_loop_resolves(run_turn):
    result, _ = run_turn("Casey", [], intent="")
    decisions = [e.get("decision") for e in result.get("audit_log", []) if e.get("phase") == "govern"]
    assert "NEED_MORE_EVIDENCE" in decisions
    assert result["decision"] in {"ALLOW", "DENY"}
    assert result.get("evidence_rounds", 0) >= 2
