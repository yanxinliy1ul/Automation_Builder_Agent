"""Minimal client for the n8n public REST API (v1), scoped to what the agent needs.

Deliberately absent: activate/publish, execute, delete. The agent cannot do these.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import urlsplit, urlunsplit

import httpx

from .config import tls_verify

# Path segments of the n8n editor UI that users tend to copy along with the address.
_UI_SEGMENTS = re.compile(
    r"/(home|workflow|workflows|credentials|executions|settings|signin|signup|projects|templates|variables|api)(/.*)?$"
)


class N8nError(RuntimeError):
    """Readable error for the user; never contains the API key."""


class NotSupported(N8nError):
    """The endpoint does not exist on this n8n version or licence."""


def normalize_base_url(raw: str, allowed_hosts: tuple[str, ...] = (), allow_http: bool = False) -> str:
    """Turn whatever the user pasted (e.g. https://x/home/workflows) into the instance base URL."""
    parts = urlsplit(raw.strip().rstrip(".,;)>\"'"))
    if parts.scheme not in {"https", "http"} or not parts.hostname:
        raise N8nError("That does not look like a web address. It should start with https://")
    if parts.scheme == "http" and not allow_http:
        raise N8nError("Only https addresses are allowed.")
    host = parts.hostname.lower()
    if allowed_hosts and not any(host == h or host.endswith("." + h) for h in allowed_hosts):
        raise N8nError(f"The address {host} is not an approved n8n platform.")
    path = _UI_SEGMENTS.sub("", parts.path.rstrip("/"))
    return urlunsplit((parts.scheme, parts.netloc, path, "", ""))


@dataclass
class N8nClient:
    base_url: str
    api_key: str
    timeout: float = 20.0
    transport: httpx.BaseTransport | None = None  # for tests

    def __repr__(self) -> str:  # keep the key out of logs and tracebacks
        return f"N8nClient(base_url={self.base_url!r})"

    @property
    def ui_url(self) -> str:
        return self.base_url

    def _request(self, method: str, path: str, **kwargs):
        try:
            with httpx.Client(
                base_url=f"{self.base_url}/api/v1",
                headers={"X-N8N-API-KEY": self.api_key, "Accept": "application/json"},
                timeout=self.timeout,
                transport=self.transport,
                verify=tls_verify(),
            ) as http:
                response = http.request(method, path, **kwargs)
        except httpx.HTTPError as exc:
            raise N8nError(f"Could not reach n8n at {self.base_url} ({type(exc).__name__}).") from None
        if response.status_code in (403, 404, 405) and method == "GET" and path == "/credentials":
            # Missing on older versions, or the API key lacks the credential:list scope.
            raise NotSupported("Listing credentials is not available for this API key.")
        if response.status_code == 401:
            raise N8nError("n8n rejected the API key (401). It may be wrong, expired or revoked.")
        if response.status_code == 403:
            raise N8nError("The API key has no permission for this action (403).")
        if response.status_code >= 400:
            try:
                detail = response.json().get("message", "")
            except ValueError:
                detail = response.text[:300]
            raise N8nError(f"n8n returned {response.status_code}: {detail}")
        return response.json() if response.content else {}

    # --- read ---------------------------------------------------------------
    def check_connection(self) -> dict:
        data = self._request("GET", "/workflows", params={"limit": 1})
        return {"base_url": self.base_url, "reachable": True, "has_workflows": bool(data.get("data"))}

    def list_workflows(self, limit: int = 50) -> list[dict]:
        data = self._request("GET", "/workflows", params={"limit": limit})
        return [
            {"id": w.get("id"), "name": w.get("name"), "active": w.get("active"), "updatedAt": w.get("updatedAt")}
            for w in data.get("data", [])
        ]

    def get_workflow(self, workflow_id: str) -> dict:
        return self._request("GET", f"/workflows/{workflow_id}")

    def list_credentials(self) -> list[dict]:
        data = self._request("GET", "/credentials")
        return [{"id": c.get("id"), "name": c.get("name"), "type": c.get("type")} for c in data.get("data", [])]

    def credential_schema(self, credential_type: str) -> dict:
        return self._request("GET", f"/credentials/schema/{credential_type}")

    # --- write (only unpublished drafts) -----------------------------------
    def create_workflow(self, workflow: dict) -> dict:
        return self._request("POST", "/workflows", json=_writable(workflow))

    def update_workflow(self, workflow_id: str, workflow: dict) -> dict:
        return self._request("PUT", f"/workflows/{workflow_id}", json=_writable(workflow))

    def workflow_url(self, workflow_id: str) -> str:
        return f"{self.base_url}/workflow/{workflow_id}"


def _writable(workflow: dict) -> dict:
    """The public API accepts only these fields; 'active' and 'tags' are read-only."""
    return {
        "name": workflow["name"],
        "nodes": workflow["nodes"],
        "connections": workflow.get("connections", {}),
        "settings": workflow.get("settings") or {"executionOrder": "v1"},
    }
