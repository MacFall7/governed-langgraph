from __future__ import annotations
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from .nodes import execute, govern, human_gate, propose
from .state import GovState

def route(state: dict) -> str:
    return {"ALLOW": "execute", "DENY": END, "REQUIRE_HUMAN": "human_gate", "NEED_MORE_EVIDENCE": "propose"}.get(state.get("decision"), END)

def build_graph(checkpointer=None):
    g = StateGraph(GovState)
    g.add_node("propose", propose)
    g.add_node("govern", govern)
    g.add_node("human_gate", human_gate)
    g.add_node("execute", execute)
    g.add_edge(START, "propose")
    g.add_edge("propose", "govern")
    g.add_conditional_edges("govern", route, ["execute", "human_gate", "propose", END])
    g.add_edge("execute", END)
    return g.compile(checkpointer=checkpointer or MemorySaver())

app = build_graph()
