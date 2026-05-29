from __future__ import annotations
import argparse
import json
import uuid
from .graph import build_graph

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="governed_langgraph")
    parser.add_argument("intent")
    parser.add_argument("--agent", default="Casey")
    parser.add_argument("--effects", nargs="*", default=["READ_REPO"])
    parser.add_argument("--approve", action="store_true")
    args = parser.parse_args(argv)
    app = build_graph()
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    state = {"intent": args.intent, "agent": args.agent, "effects": args.effects,
        "budget": {"max_steps": 8, "steps_used": 0, "max_tool_calls": 8, "tool_calls_used": 0}, "evidence_rounds": 0}
    result = app.invoke(state, config=config)
    if "__interrupt__" in result:
        from langgraph.types import Command
        result = app.invoke(Command(resume="approve" if args.approve else "reject"), config=config)
    print(f"decision: {result.get('decision')}")
    print(f"deh_evidence: {result.get('deh_evidence')}")
    print("audit_log:")
    for entry in result.get("audit_log", []):
        print("  " + json.dumps(entry))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
