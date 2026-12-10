"""Graph state. Contains no secrets: the n8n API key lives only in the ConnectionStore."""

from __future__ import annotations

from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages

PHASES = ("understand", "specify", "build")  # connecting to n8n is a precondition, not a phase

# Specification documents per phase, named after the files in templates/.
PHASE_DOCUMENTS = {
    "understand": ("open-questions", "as-is-process", "qualification"),
    "specify": ("task-card",),
    "build": ("workflow-design", "conformance-report"),
}

NEXT_PHASE = {"understand": "specify", "specify": "build"}


def merge_dicts(old: dict | None, new: dict | None) -> dict:
    return {**(old or {}), **(new or {})}


class AgentState(TypedDict, total=False):
    messages: Annotated[list[AnyMessage], add_messages]
    phase: str
    connection: dict | None  # {"base_url", "reachable", ...} – never the key
    just_connected: bool
    connect_error: str | None
    use_case: str | None
    artifacts: Annotated[dict[str, str], merge_dicts]  # document name -> Markdown
    confirmations: Annotated[dict[str, str], merge_dicts]  # phase -> user's confirmation note
    workflows: Annotated[dict[str, str], merge_dicts]  # workflow id -> editor URL


def allowed_documents(phase: str) -> tuple[str, ...]:
    """Documents of the current phase and all earlier ones (earlier ones may be updated)."""
    docs: list[str] = []
    for p in ("understand", "specify", "build"):
        docs += PHASE_DOCUMENTS[p]
        if p == phase:
            break
    return tuple(docs)
