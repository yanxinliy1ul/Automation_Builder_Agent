"""Read-only access to Docupedia (Confluence Data Center REST API), limited to allowlisted spaces.

Purpose: let the agent look up company-specific n8n guidance (access, environments,
costs, connecting systems, security) instead of guessing. No write methods exist.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass

import httpx

from .config import tls_verify

MAX_PAGE_CHARS = 12_000


class DocupediaError(RuntimeError):
    """Readable error; never contains the token."""


@dataclass
class DocupediaClient:
    base_url: str  # e.g. https://inside-docupedia.bosch.com/confluence2
    spaces: tuple[str, ...]  # allowlisted space keys; empty = disabled
    token: str = ""  # personal access token (service account or user); empty = anonymous
    timeout: float = 20.0
    transport: httpx.BaseTransport | None = None  # for tests

    def __repr__(self) -> str:
        return f"DocupediaClient(base_url={self.base_url!r}, spaces={self.spaces!r})"

    def _get(self, path: str, params: dict | None = None) -> dict:
        if not self.spaces:
            raise DocupediaError("Docupedia is not configured (no allowed spaces).")
        headers = {"Accept": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        try:
            with httpx.Client(timeout=self.timeout, transport=self.transport, verify=tls_verify()) as http:
                response = http.get(f"{self.base_url.rstrip('/')}/rest/api{path}", params=params, headers=headers)
        except httpx.HTTPError as exc:
            raise DocupediaError(f"Could not reach Docupedia ({type(exc).__name__}).") from None
        if response.status_code in (401, 403):
            raise DocupediaError(f"Docupedia refused access ({response.status_code}).")
        if response.status_code == 429:
            raise DocupediaError(
                "Docupedia rate limit reached (429). Anonymous access is limited; configure a token. "
                "Continue without Docupedia and say that company-specific details are unverified."
            )
        if response.status_code == 404:
            raise DocupediaError("Page not found or not visible.")
        if response.status_code >= 400:
            raise DocupediaError(f"Docupedia returned {response.status_code}.")
        return response.json()

    def search(self, query: str, limit: int = 8) -> list[dict]:
        words = _safe(query)
        if not words:
            raise DocupediaError("Search with a few keywords.")
        space_list = ", ".join(f'"{_safe(s)}"' for s in self.spaces)
        cql = f'type=page AND space in ({space_list}) AND text~"{words}"'
        data = self._get("/content/search", {"cql": cql, "limit": max(1, min(limit, 20)), "expand": "space"})
        return [
            {
                "id": page.get("id"),
                "title": page.get("title"),
                "space": (page.get("space") or {}).get("key"),
                "url": self._web_url(page),
            }
            for page in data.get("results", [])
        ]

    def read_page(self, page_id: str) -> dict:
        if not str(page_id).isdigit():
            raise DocupediaError("A page id is a number, as returned by search.")
        page = self._get(f"/content/{page_id}", {"expand": "body.storage,space,version"})
        space = (page.get("space") or {}).get("key")
        if space not in self.spaces:
            raise DocupediaError("That page is outside the allowed Docupedia spaces.")
        text = html_to_text((page.get("body") or {}).get("storage", {}).get("value", ""))
        if len(text) > MAX_PAGE_CHARS:
            text = text[:MAX_PAGE_CHARS] + " ...[truncated]"
        return {
            "id": page.get("id"),
            "title": page.get("title"),
            "space": space,
            "updated": (page.get("version") or {}).get("when"),
            "url": self._web_url(page),
            "text": text,
        }

    def _web_url(self, page: dict) -> str | None:
        webui = (page.get("_links") or {}).get("webui")
        return f"{self.base_url.rstrip('/')}{webui}" if webui else None


def _safe(value: str) -> str:
    """Strip characters that could break out of a quoted CQL value."""
    return re.sub(r'["\\]', " ", str(value)).strip()


def html_to_text(markup: str) -> str:
    text = re.sub(r"<(style|script)[^>]*>.*?</\1>", " ", markup, flags=re.S | re.I)
    text = re.sub(r"</(p|h\d|li|tr|div)>|<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    return re.sub(r"\n{2,}", "\n", text).strip()
