from __future__ import annotations
import uuid
import pytest
from governed_langgraph.graph import build_graph

@pytest.fixture
def app():
    return build_graph()

@pytest.fixture
def run_turn(app):
    def _run(agent: str, effects: list[str], intent: str = "demo", **extra):
        config = {"configurable": {"thread_id": str(uuid.uuid4())}}
        state = {"intent": intent, "agent": agent, "effects": effects,
            "budget": {"max_steps": 8, "steps_used": 0, "max_tool_calls": 8, "tool_calls_used": 0}, "evidence_rounds": 0}
        state.update(extra)
        result = app.invoke(state, config=config)
        return result, config
    return _run
