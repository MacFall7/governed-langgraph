from __future__ import annotations
from governed_langgraph.policy import out_of_scope

def test_casey_in_scope_allows(run_turn):
    result, _ = run_turn("Casey", ["READ_REPO", "RUN_TESTS"])
    assert result["decision"] == "ALLOW"

def test_casey_out_of_scope_denied(run_turn):
    result, _ = run_turn("Casey", ["DEPLOY"])
    assert result["decision"] == "DENY"

def test_riley_cannot_write_patch(run_turn):
    result, _ = run_turn("Riley", ["WRITE_PATCH"])
    assert result["decision"] == "DENY"

def test_out_of_scope_helper():
    assert out_of_scope("Riley", ["WRITE_PATCH"]) is True
    assert out_of_scope("Casey", ["READ_REPO"]) is False
    assert out_of_scope("Human", ["DEPLOY"]) is False

def test_unknown_agent_fails_closed():
    assert out_of_scope("Mallory", ["READ_REPO"]) is True
