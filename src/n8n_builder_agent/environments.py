"""Which environment (Sandbox, Development, Production, ...) an n8n address belongs to."""

from __future__ import annotations

import re
from functools import lru_cache
from importlib import resources
from urllib.parse import urlsplit

import yaml

from .n8n_client import N8nError


@lru_cache(maxsize=1)
def environments() -> list[dict]:
    text = resources.files("n8n_builder_agent").joinpath("data/environments.yaml").read_text("utf-8")
    return yaml.safe_load(text) or []


def lookup(base_url: str) -> dict | None:
    host = (urlsplit(base_url).hostname or "").lower()
    return next((e for e in environments() if e["host"].lower() == host), None)


def check_buildable(base_url: str) -> dict:
    """Returns the environment info for the connection, or raises if building there is not allowed."""
    env = lookup(base_url)
    if env is None:
        return {"environment": "unknown", "environment_note": ""}
    if not env.get("buildable", True):
        alternatives = ", ".join(f"{e['name']} (https://{e['host']})" for e in environments() if e.get("buildable"))
        raise N8nError(f"This is the {env['name']} environment. {env['note']} Please use: {alternatives}.")
    return {"environment": env["name"], "environment_note": env["note"]}


def from_text(text: str) -> str | None:
    """'Sandbox' / 'Development' / 'dev' in a message -> that environment's address (buildable ones only)."""
    words = set(re.findall(r"[a-z0-9-]+", text.lower()))
    for env in environments():
        names = {env["name"].lower()} | ({"dev"} if env["name"].lower() == "development" else set())
        if env.get("buildable", True) and words & names:
            return f"https://{env['host']}"
    return None


def overview() -> str:
    """Short list for the onboarding guide."""
    return "\n".join(
        f"- **{e['name']}** – https://{e['host']}" + ("" if e.get("buildable", True) else " (not for building)")
        for e in environments()
    )
