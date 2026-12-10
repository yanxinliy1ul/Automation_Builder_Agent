"""Tools the LLM may call. Write actions pause the graph for the user's approval.

Tools are built per call as closures over a ToolContext, so the n8n client (which
holds the API key) is never part of the graph state or the tool arguments.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field

from langchain_core.tools import BaseTool, tool
from langgraph.types import interrupt

from . import credentials
from .docupedia import DocupediaClient
from .n8n_client import N8nClient, N8nError, NotSupported
from .skills import SkillLibrary
from .state import NEXT_PHASE, AgentState, allowed_documents
from .validation import validate_workflow

MAX_RESULT = 30_000

# Tools that pause for approval. At most one of them per model turn (see graph.tools_node).
APPROVAL_TOOLS = {"request_phase_change", "create_workflow", "update_workflow"}


@dataclass
class ToolContext:
    skills: SkillLibrary
    state: AgentState
    client: N8nClient | None
    docupedia: DocupediaClient | None = None
    updates: dict = field(default_factory=dict)

    @property
    def phase(self) -> str:
        return self.updates.get("phase") or self.state.get("phase", "understand")


def _clip(text: str) -> str:
    return text if len(text) <= MAX_RESULT else text[:MAX_RESULT] + "\n...[truncated]"


def _json(data) -> str:
    return _clip(json.dumps(data, indent=1, ensure_ascii=False))


def _approval(kind: str, **payload) -> tuple[bool, str]:
    answer = interrupt({"type": kind, **payload})
    if isinstance(answer, dict):
        return bool(answer.get("approved")), str(answer.get("comment", ""))
    return bool(answer), ""


def make_tools(ctx: ToolContext) -> list[BaseTool]:
    def need_client() -> N8nClient:
        if ctx.client is None:
            raise N8nError("Not connected to n8n. The user has to connect first.")
        return ctx.client

    # --- knowledge ----------------------------------------------------------
    @tool
    def read_skill(skill: str, file: str = "SKILL.md") -> str:
        """Read a skill's SKILL.md or one of its reference files (relative path, e.g. references/design-principles.md)."""
        return _clip(ctx.skills.read(skill, file))

    @tool
    def list_skill_files(skill: str) -> str:
        """List the files of a skill."""
        return "\n".join(ctx.skills.files(skill))

    @tool
    def get_template(name: str) -> str:
        """Get a specification template, e.g. task-card, qualification, workflow-design."""
        return ctx.skills.template(name)

    @tool
    def search_docupedia(keywords: str) -> str:
        """Search the company's n8n documentation in Docupedia (access, environments, costs, connecting
        systems, network, security, data protection). Use 2-5 keywords, not a sentence."""
        if ctx.docupedia is None:
            return "Docupedia is not configured. Rely on the skills and say that company-specific details are unverified."
        return _json(ctx.docupedia.search(keywords))

    @tool
    def read_docupedia_page(page_id: str) -> str:
        """Read a Docupedia page found by search_docupedia. Cite its title and URL when you use it."""
        if ctx.docupedia is None:
            return "Docupedia is not configured."
        return _json(ctx.docupedia.read_page(page_id))

    # --- specification ------------------------------------------------------
    @tool
    def set_use_case(name: str) -> str:
        """Set a short name for the business use case, e.g. 'tender-mailbox-triage'."""
        ctx.updates["use_case"] = name.strip()
        return f"Use case set to {name.strip()}."

    @tool
    def save_document(name: str, content: str) -> str:
        """Save (create or replace) a specification document in Markdown. name is a template name."""
        allowed = allowed_documents(ctx.phase)
        if name not in allowed:
            return f"Not allowed in phase {ctx.phase}. Allowed documents: {', '.join(allowed)}."
        ctx.updates.setdefault("artifacts", {})[name] = content
        return f"Saved {name} ({len(content)} characters)."

    @tool
    def request_phase_change(summary: str) -> str:
        """Ask the user to confirm the current phase's documents and move to the next phase.
        summary: a plain-language summary of what was agreed, for the user to confirm."""
        current = ctx.phase
        target = NEXT_PHASE.get(current)
        if not target:
            return f"There is no phase after {current}."
        artifacts = {**(ctx.state.get("artifacts") or {}), **ctx.updates.get("artifacts", {})}
        approved, comment = _approval(
            "approve_phase",
            current_phase=current,
            next_phase=target,
            summary=summary,
            documents={k: v for k, v in artifacts.items() if k in allowed_documents(current)},
        )
        if not approved:
            return f"The user did not confirm yet. Their comment: {comment or '(none)'}. Stay in {current}."
        ctx.updates["phase"] = target
        ctx.updates.setdefault("confirmations", {})[current] = comment or "confirmed"
        return f"The user confirmed the {current} phase. Now in phase {target}. Comment: {comment or '(none)'}"

    # --- n8n read -----------------------------------------------------------
    @tool
    def list_workflows() -> str:
        """List the workflows on the user's n8n instance (id, name, active)."""
        return _json(need_client().list_workflows())

    @tool
    def get_workflow(workflow_id: str) -> str:
        """Read one workflow (nodes, connections, settings)."""
        return _json(need_client().get_workflow(workflow_id))

    @tool
    def list_credentials() -> str:
        """List the credentials the API key can see (id, name, type; never secret values)."""
        try:
            return _json(need_client().list_credentials())
        except NotSupported:
            return (
                "This n8n version cannot list credentials via the API. Ask the user to open the credential in n8n "
                "and copy its ID from the browser address bar (the part after /credentials/). The ID is not secret."
            )

    @tool
    def get_credential_schema(credential_type: str) -> str:
        """Get the fields of an n8n credential type, e.g. httpHeaderAuth. Also confirms the type exists."""
        return _json(need_client().credential_schema(credential_type))

    @tool
    def credential_setup_guide(system: str, suggested_name: str) -> str:
        """Step-by-step guide for the user to create a credential for a system (e.g. sharepoint, databricks)
        in the n8n UI. suggested_name: the name the user should give it, e.g. 'SharePoint - tender team'."""
        base = ctx.client.ui_url if ctx.client else "<your n8n address>"
        return credentials.setup_guide(system, base, suggested_name)

    # --- n8n write (drafts, approval required) ------------------------------
    @tool
    def validate_workflow_json(workflow_json: str) -> str:
        """Run static checks on n8n workflow JSON without sending it anywhere."""
        workflow, error = _parse(workflow_json)
        if error:
            return error
        problems = validate_workflow(workflow)
        return "Static checks passed." if not problems else "Problems:\n- " + "\n- ".join(problems)

    @tool
    def create_workflow(workflow_json: str, change_summary: str) -> str:
        """Create a new UNPUBLISHED workflow draft on the user's n8n after the user approves.
        workflow_json: complete workflow JSON with name, nodes, connections, settings.
        change_summary: plain-language explanation of what the workflow does, for the user."""
        return _write(None, workflow_json, change_summary)

    @tool
    def update_workflow(workflow_id: str, workflow_json: str, change_summary: str) -> str:
        """Replace an existing workflow with new JSON after the user approves. The workflow stays unpublished
        unless it already was published (then tell the user that the change affects the live workflow)."""
        return _write(workflow_id, workflow_json, change_summary)

    def _write(workflow_id: str | None, workflow_json: str, change_summary: str) -> str:
        if ctx.phase != "build":
            return "Workflows can only be created or changed in the Build phase, after the Task Card is confirmed."
        client = need_client()
        workflow, error = _parse(workflow_json)
        if error:
            return error
        problems = validate_workflow(workflow)
        if problems:
            return "Not sent. Fix these problems first:\n- " + "\n- ".join(problems)
        live = False
        if workflow_id:
            live = bool(client.get_workflow(workflow_id).get("active"))
        approved, comment = _approval(
            "approve_workflow",
            action="update" if workflow_id else "create",
            workflow_id=workflow_id,
            target=client.base_url,
            affects_live_workflow=live,
            summary=change_summary,
            node_names=[n.get("name") for n in workflow.get("nodes", [])],
            workflow=workflow,
        )
        if not approved:
            return f"The user did not approve. Nothing was changed. Comment: {comment or '(none)'}"
        result = client.update_workflow(workflow_id, workflow) if workflow_id else client.create_workflow(workflow)
        new_id = str(result.get("id", workflow_id))
        url = client.workflow_url(new_id)
        ctx.updates.setdefault("workflows", {})[new_id] = url
        return (
            f"Done ({'updated' if workflow_id else 'created as unpublished draft'}). Workflow id {new_id}, "
            f"open it at {url}. Static checks only; it has not been executed. Comment: {comment or '(none)'}"
        )

    return [
        read_skill,
        list_skill_files,
        get_template,
        search_docupedia,
        read_docupedia_page,
        set_use_case,
        save_document,
        request_phase_change,
        list_workflows,
        get_workflow,
        list_credentials,
        get_credential_schema,
        credential_setup_guide,
        validate_workflow_json,
        create_workflow,
        update_workflow,
    ]


def _parse(workflow_json: str) -> tuple[dict | None, str | None]:
    try:
        data = json.loads(workflow_json) if isinstance(workflow_json, str) else workflow_json
    except json.JSONDecodeError as exc:
        return None, f"workflow_json is not valid JSON: {exc}"
    if not isinstance(data, dict):
        return None, "workflow_json must be a JSON object."
    return data, None
