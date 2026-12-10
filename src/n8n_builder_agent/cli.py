"""Terminal chat for demos and manual testing:  python -m n8n_builder_agent.cli"""

from __future__ import annotations

import json
import sys
import uuid

from .agent import BuilderAgent, Reply


def _show(reply: Reply) -> None:
    if reply.text:
        print(f"\nAgent [{reply.phase or '-'}]:\n{reply.text}\n")
    approval = reply.pending_approval
    if approval:
        print("=" * 60)
        print(f"APPROVAL NEEDED: {approval.get('type')}")
        for key in ("action", "target", "workflow_id", "current_phase", "next_phase", "affects_live_workflow"):
            if approval.get(key) not in (None, ""):
                print(f"  {key}: {approval[key]}")
        print(f"\n{approval.get('summary', '')}\n")
        if approval.get("node_names"):
            print("  nodes: " + ", ".join(map(str, approval["node_names"])))
        print("Type 'yes' to approve, 'json' to see details, anything else to reject with that comment.")
        print("=" * 60)


def main() -> None:
    # Windows consoles default to a legacy code page that cannot print ✔, Chinese, etc.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    agent = BuilderAgent()
    thread = str(uuid.uuid4())
    print("n8n Solution Builder – type 'quit' to exit.\n")
    _show(agent.chat(thread, "Hello"))
    while True:
        try:
            text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if text.lower() in {"quit", "exit"}:
            break
        if not text:
            continue
        pending = agent._pending(agent._config(thread))
        if pending and text.lower() == "json":
            print(json.dumps(pending.get("workflow") or pending.get("documents"), indent=2, ensure_ascii=False))
            continue
        _show(agent.chat(thread, text))


if __name__ == "__main__":
    main()
