from __future__ import annotations
from governed_langgraph.policy import risk_of, unknown_effects

def test_read_secrets_always_denied(run_turn):
    result, _ = run_turn("Casey", ["READ_REPO", "READ_SECRETS"])
    assert result["decision"] == "DENY"

def test_unknown_effect_denied(run_turn):
    result, _ = run_turn("Human", ["LAUNCH_MISSILE"])
    assert result["decision"] == "DENY"

def test_unknown_effect_helper():
    assert unknown_effects(["READ_REPO", "LAUNCH_MISSILE"]) == {"LAUNCH_MISSILE"}

def test_unknown_effect_scores_max_risk():
    assert risk_of(["LAUNCH_MISSILE"]) == 1.0

def test_denied_run_never_executes(run_turn):
    result, _ = run_turn("Casey", ["READ_SECRETS"])
    phases = [e.get("phase") for e in result.get("audit_log", [])]
    assert "execute" not in phases
