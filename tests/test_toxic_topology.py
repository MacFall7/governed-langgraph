from __future__ import annotations
from governed_langgraph.policy import toxic

def test_read_repo_then_network_is_toxic():
    assert toxic(["READ_REPO", "NETWORK_CALL"]) is True

def test_either_effect_alone_is_clean():
    assert toxic(["READ_REPO"]) is False
    assert toxic(["NETWORK_CALL"]) is False

def test_toxic_pair_requires_human(run_turn):
    result, _ = run_turn("Human", ["READ_REPO", "NETWORK_CALL"])
    assert result["decision"] == "REQUIRE_HUMAN"
