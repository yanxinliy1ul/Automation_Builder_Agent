"""Static checks of a workflow before it is sent to n8n. Static only: no execution."""

from __future__ import annotations

import re


def validate_workflow(workflow: dict) -> list[str]:
    """Returns a list of problems; empty means it passed the static checks."""
    problems: list[str] = []
    if not isinstance(workflow, dict):
        return ["Workflow must be a JSON object."]
    if not str(workflow.get("name", "")).strip():
        problems.append("Workflow needs a name.")
    nodes = workflow.get("nodes")
    if not isinstance(nodes, list) or not nodes:
        return problems + ["Workflow needs at least one node."]

    names: set[str] = set()
    for i, node in enumerate(nodes):
        label = node.get("name", f"#{i}") if isinstance(node, dict) else f"#{i}"
        if not isinstance(node, dict):
            problems.append(f"Node {label} is not an object.")
            continue
        for key in ("name", "type", "typeVersion", "position", "parameters"):
            if key not in node:
                problems.append(f"Node {label} is missing '{key}'.")
        if node.get("name") in names:
            problems.append(f"Duplicate node name '{label}'.")
        names.add(node.get("name"))
        pos = node.get("position")
        if pos is not None and not (isinstance(pos, list) and len(pos) == 2):
            problems.append(f"Node {label}: position must be [x, y].")
        for cred_type, ref in (node.get("credentials") or {}).items():
            if not isinstance(ref, dict) or not ref.get("id"):
                problems.append(f"Node {label}: credential '{cred_type}' must reference an existing credential id.")
        if _contains_literal_secret(node.get("parameters", {})):
            problems.append(f"Node {label}: parameters look like they contain a secret. Use an n8n credential instead.")

    if not any(_is_trigger(n) for n in nodes if isinstance(n, dict)):
        problems.append("Workflow has no trigger node (manual, schedule, webhook, app trigger...).")

    connections = workflow.get("connections", {})
    if not isinstance(connections, dict):
        problems.append("'connections' must be an object.")
        return problems
    for source, outputs in connections.items():
        if source not in names:
            problems.append(f"Connection from unknown node '{source}'.")
        for groups in (outputs or {}).values():
            for group in groups or []:
                for link in group or []:
                    if link.get("node") not in names:
                        problems.append(f"Connection from '{source}' to unknown node '{link.get('node')}'.")
    return problems


def _is_trigger(node: dict) -> bool:
    node_type = str(node.get("type", "")).lower()
    return "trigger" in node_type or node_type.endswith((".webhook", ".formtrigger", ".manualtrigger"))


def _contains_literal_secret(value, key: str = "") -> bool:
    if isinstance(value, dict):
        return any(_contains_literal_secret(v, k) for k, v in value.items())
    if isinstance(value, list):
        return any(_contains_literal_secret(v, key) for v in value)
    if isinstance(value, str) and value and not value.startswith("="):
        if re.search(r"(api[_-]?key|password|secret|token)$", key, re.IGNORECASE) and len(value) >= 8:
            return True
        return bool(re.search(r"bearer\s+[\w.-]{12,}", value, re.IGNORECASE))
    return False
