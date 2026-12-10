"""Step 0: find out which n8n platform the user works on and connect to it.

The API key is extracted and redacted *before* a message enters the graph, so it is
never sent to the LLM and never written to a checkpoint. Live clients are kept in a
process-local store keyed by thread id.
"""

from __future__ import annotations

import re
import threading
from dataclasses import dataclass

from . import environments
from .n8n_client import N8nClient, N8nError, normalize_base_url

REDACTED = "[n8n API key received and removed from the chat]"

_URL = re.compile(r"https?://[^\s<>\"']+", re.IGNORECASE)
_JWT = re.compile(r"\beyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]{8,}\b")
_PREFIXED = re.compile(r"\bn8n_api_[\w-]{16,}\b")
_GENERIC = re.compile(r"(?<![\w/.:-])[A-Za-z0-9_\-]{32,}(?![\w/.-])")


@dataclass
class Extraction:
    text: str  # message with the key redacted
    url: str | None = None
    api_key: str | None = None


def extract_connection(message: str) -> Extraction:
    url_match = _URL.search(message)
    url = url_match.group(0) if url_match else None
    without_url = _URL.sub(" ", message)
    key_match = _JWT.search(without_url) or _PREFIXED.search(without_url) or _GENERIC.search(without_url)
    key = key_match.group(0) if key_match else None
    text = message.replace(key, REDACTED) if key else message
    return Extraction(text=text, url=url, api_key=key)


class ConnectionStore:
    """Thread id -> connected N8nClient. Not persisted: secrets stay in memory only."""

    def __init__(self):
        self._clients: dict[str, N8nClient] = {}
        self._pending_url: dict[str, str] = {}
        self._lock = threading.Lock()

    def get(self, thread_id: str) -> N8nClient | None:
        with self._lock:
            return self._clients.get(thread_id)

    def set(self, thread_id: str, client: N8nClient) -> None:
        with self._lock:
            self._clients[thread_id] = client
            self._pending_url.pop(thread_id, None)

    def remember_url(self, thread_id: str, url: str) -> None:
        with self._lock:
            self._pending_url[thread_id] = url

    def pending_url(self, thread_id: str) -> str | None:
        with self._lock:
            return self._pending_url.get(thread_id)

    def drop(self, thread_id: str) -> None:
        with self._lock:
            self._clients.pop(thread_id, None)
            self._pending_url.pop(thread_id, None)


def try_connect(
    store: ConnectionStore,
    thread_id: str,
    extraction: Extraction,
    allowed_hosts: tuple[str, ...] = (),
    allow_http: bool = False,
    client_factory=N8nClient,
) -> tuple[dict | None, str | None]:
    """Returns (connection_info, error). Both None means: not enough information yet."""
    given = extraction.url or environments.from_text(extraction.text)  # address, or "Sandbox"/"Development"
    url = given or store.pending_url(thread_id)
    if given:
        try:
            base = normalize_base_url(given, allowed_hosts, allow_http)
            environments.check_buildable(base)
            store.remember_url(thread_id, base)
        except N8nError as exc:
            return None, str(exc)
    if not (url and extraction.api_key):
        return None, None
    try:
        base_url = normalize_base_url(url, allowed_hosts, allow_http)
        env = environments.check_buildable(base_url)
        client = client_factory(base_url=base_url, api_key=extraction.api_key)
        info = {**client.check_connection(), **env}
    except N8nError as exc:
        return None, str(exc)
    store.set(thread_id, client)
    return info, None


def onboarding_message(pending_url: str | None, error: str | None) -> str:
    """Deterministic, step-by-step guide shown until the connection works (no LLM involved)."""
    lines = []
    if error:
        lines += [f"I could not connect yet: {error}", ""]
    if not pending_url:
        lines += [
            "Before we build anything, I need to know **which n8n platform is yours**, "
            "so that everything ends up in the right place.",
            "",
            "**Step 1 – which n8n?**",
        ]
        if environments.environments():
            lines += [
                "Just reply **Sandbox** or **Development**. If you are new or just want to try, "
                "choose Sandbox (free). For a real team use case, choose Development.",
                environments.overview(),
                "",
                "Using another n8n? Copy the address from your browser's address bar and paste it here.",
                "",
            ]
        else:
            lines += [
                "1. Open n8n in your browser, the way you normally do.",
                "2. Copy the address from the address bar at the top (it starts with `https://`).",
                "3. Paste it here. It is fine if it ends with something like `/home/workflows`.",
                "",
            ]
    else:
        lines += [f"Your n8n address: `{pending_url}` ✔", ""]
    lines += [
        "**Step 2 – a personal API key** (this lets me work in your n8n on your behalf)",
        "1. In n8n, click your name or the **⋯** menu at the bottom left and open **Settings**.",
        "2. Choose **n8n API** in the left menu.",
        "3. Click **Create an API key**. Give it a label such as `AI builder` and pick an expiry date.",
        "4. Copy the key (you only see it once) and paste it here.",
        "",
        "If you do not see **n8n API** in the settings, the API is switched off for your account. "
        "Please ask your n8n platform administrator to enable it for you.",
        "",
        "Your key is only used to talk to your n8n. I remove it from the chat right away and "
        "never show it to the AI model.",
    ]
    return "\n".join(lines)


def connected_message(info: dict) -> str:
    env = info.get("environment")
    env_line = f"Environment: **{env}**. {info.get('environment_note', '')}\n\n" if env and env != "unknown" else ""
    return (
        f"Connected to your n8n at `{info['base_url']}` ✔\n\n{env_line}"
        "Now tell me what you would like to automate, in your own words. "
        "No technical terms needed."
    )
