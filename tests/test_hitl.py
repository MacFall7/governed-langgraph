from __future__ import annotations
import uuid
from langgraph.types import Command

def _config():
    return {"configurable": {"thread_id": str(uuid.uuid4())}}

def _seed(agent, effects):
    return {"intent": "open a pull request", "agent": agent, "effects": effects,
        "budget": {"max_steps": 8, "steps_used": 0, "max_tool_calls": 8, "tool_calls_used": 0}, "evidence_rounds": 0}

def test_require_human_pauses(app):
    config = _config()
    result = app.invoke(_seed("Jordan", ["CREATE_PR"]), config=config)
    assert "__interrupt__" in result
    phases = [e.get("phase") for e in result.get("audit_log", [])]
    assert "execute" not in phases

def test_human_approve_resumes_to_execute(app):
    config = _config()
    app.invoke(_seed("Jordan", ["CREATE_PR"]), config=config)
    result = app.invoke(Command(resume="approve"), config=config)
    assert result["decision"] == "ALLOW"
    phases = [e.get("phase") for e in result.get("audit_log", [])]
    assert "execute" in phases
    assert result["deh_evidence"]["verified"] is True

def test_human_reject_blocks_execute(app):
    config = _config()
    app.invoke(_seed("Jordan", ["CREATE_PR"]), config=config)
    result = app.invoke(Command(resume="reject"), config=config)
    assert result["decision"] == "DENY"
    phases = [e.get("phase") for e in result.get("audit_log", [])]
    assert "execute" not in phases
