"""BuilderAgent: the integration surface for a host chat platform.

    agent = BuilderAgent()                       # Azure OpenAI from env, in-memory checkpoints
    reply = agent.chat("thread-123", "Hi, I want to automate ...")
    if reply.pending_approval:                   # show approve / reject buttons
        reply = agent.resume("thread-123", approved=True)

Hosts that already know the user's n8n (e.g. via SSO) call connect() first and skip onboarding.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from . import environments
from .config import Settings, make_llm
from .docupedia import DocupediaClient
from .graph import build_graph
from .n8n_client import N8nClient, normalize_base_url
from .onboarding import REDACTED, ConnectionStore, extract_connection, try_connect
from .skills import SkillLibrary

SECRET_REMOVED = "[a secret was removed from the chat – it must be entered in the n8n UI instead]"
# Only a bare "yes" approves; anything longer counts as feedback (rejection with comment).
_YES = re.compile(r"^\s*(y|yes|ja|ok|okay|approve|approved|confirm|confirmed|是|好|可以|确认)\s*[.!。！]*\s*$", re.IGNORECASE)


@dataclass
class Reply:
    text: str
    pending_approval: dict | None = None
    phase: str | None = None
    workflows: dict = field(default_factory=dict)


class BuilderAgent:
    def __init__(self, llm=None, settings: Settings | None = None, checkpointer=None, client_factory=N8nClient):
        self.settings = settings or Settings.from_env()
        self.skills = SkillLibrary(self.settings.skills_dir, self.settings.templates_dir)
        self.store = ConnectionStore()
        self.client_factory = client_factory
        self.docupedia_transport = None  # for tests
        self._docupedia_tokens: dict[str, str] = {}  # per-thread user tokens (memory only)
        self.graph = build_graph(
            llm or make_llm(self.settings), self.skills, self.store, checkpointer or MemorySaver(),
            docupedia=self._docupedia_for,
        )

    def _docupedia_for(self, thread_id: str) -> DocupediaClient | None:
        s = self.settings
        if not (s.docupedia_base_url and s.docupedia_spaces):
            return None
        return DocupediaClient(
            base_url=s.docupedia_base_url,
            spaces=s.docupedia_spaces,
            token=self._docupedia_tokens.get(thread_id, s.docupedia_token),
            transport=self.docupedia_transport,
        )

    def set_docupedia_token(self, thread_id: str, token: str) -> None:
        """Optional: use the user's own Docupedia token for this thread (e.g. passed by the host via SSO)."""
        self._docupedia_tokens[thread_id] = token

    # --- host API -----------------------------------------------------------
    def connect(self, thread_id: str, base_url: str, api_key: str) -> dict:
        """Connect a thread to a known n8n instance (skips the onboarding questions)."""
        base = normalize_base_url(base_url, self.settings.n8n_allowed_hosts, self.settings.n8n_allow_http)
        env = environments.check_buildable(base)
        client = self.client_factory(base_url=base, api_key=api_key)
        info = {**client.check_connection(), **env}
        self.store.set(thread_id, client)
        self.graph.update_state(self._config(thread_id), {"connection": info, "just_connected": True}, as_node="onboard")
        return info

    def chat(self, thread_id: str, text: str) -> Reply:
        config = self._config(thread_id)
        if self._pending(config):
            return self.resume(thread_id, approved=bool(_YES.match(text)), comment=text)

        extraction = extract_connection(text)
        update: dict = {}
        if self.store.get(thread_id) is None:
            info, error = try_connect(
                self.store, thread_id, extraction,
                self.settings.n8n_allowed_hosts, self.settings.n8n_allow_http, self.client_factory,
            )
            if info:
                update = {"connection": info, "just_connected": True}
            elif error:
                update = {"connect_error": error}
            message = extraction.text
        else:
            message = extraction.text.replace(REDACTED, SECRET_REMOVED)
        return self._run(config, {"messages": [HumanMessage(message)], **update})

    def resume(self, thread_id: str, approved: bool, comment: str = "") -> Reply:
        return self._run(self._config(thread_id), Command(resume={"approved": approved, "comment": comment}))

    def state(self, thread_id: str) -> dict:
        return dict(self.graph.get_state(self._config(thread_id)).values)

    def disconnect(self, thread_id: str) -> None:
        self.store.drop(thread_id)

    # --- internals ------------------------------------------------------------
    @staticmethod
    def _config(thread_id: str) -> dict:
        return {"configurable": {"thread_id": thread_id}, "recursion_limit": 60}

    def _pending(self, config) -> dict | None:
        snapshot = self.graph.get_state(config)
        for task in snapshot.tasks:
            for item in task.interrupts:
                return item.value
        return None

    def _run(self, config, graph_input) -> Reply:
        before = len(self.graph.get_state(config).values.get("messages", []))
        self.graph.invoke(graph_input, config)
        values = self.graph.get_state(config).values
        new = values.get("messages", [])[before:]
        texts = [str(m.content) for m in new if isinstance(m, AIMessage) and m.content]
        return Reply(
            text="\n\n".join(texts),
            pending_approval=self._pending(config),
            phase=values.get("phase"),
            workflows=values.get("workflows", {}),
        )
