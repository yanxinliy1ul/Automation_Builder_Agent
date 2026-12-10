"""Credential guidance: which credential a system needs and how the user creates it in n8n."""

from __future__ import annotations

from functools import lru_cache
from importlib import resources

import yaml


@lru_cache(maxsize=1)
def catalog() -> dict[str, dict]:
    text = resources.files("n8n_builder_agent").joinpath("data/credential_catalog.yaml").read_text("utf-8")
    return yaml.safe_load(text) or {}


def find(system: str) -> tuple[str, dict] | None:
    key = system.strip().lower().replace(" ", "_").replace("-", "_")
    entries = catalog()
    if key in entries:
        return key, entries[key]
    for name, entry in entries.items():
        if key in name or key in entry.get("display", "").lower() or key == entry.get("credential_type", "").lower():
            return name, entry
    return None


def setup_guide(system: str, base_url: str, suggested_name: str) -> str:
    match = find(system)
    if not match:
        known = ", ".join(entry["display"] for entry in catalog().values())
        return (
            f"No guide for '{system}' in the catalog. Known systems: {known}. "
            "Use the official n8n skill n8n-credentials-and-security-official and the credential "
            "schema tool to work out the credential type, then guide the user the same way."
        )
    _, entry = match
    steps = [
        f"Credential for **{entry['display']}** (n8n type `{entry['credential_type']}`, used by: {entry['node_hint']}).",
        "",
        f"Before you start: {entry['needs_admin']}",
    ]
    if entry.get("how_to_get_secret"):
        steps.append(f"Where to get the secret: {entry['how_to_get_secret']}")
    if entry.get("extra"):
        steps.append(f"Also needed: {entry['extra']}")
    actions = [
        f"Open {base_url}/home/credentials",
        "Click **Create credential** (or the arrow next to **Create** → **Credential**).",
        f"Search for **{entry['display'].split(' (')[0]}** and select it.",
        "Fill in: " + "; ".join(entry["user_fields"]) + ".",
    ]
    if entry.get("auth") == "oauth2":
        actions.append("Click **Connect my account** and sign in with your company account.")
    actions.append(f"Name it exactly `{suggested_name}` (top left) and click **Save**.")
    steps += ["", "Steps in n8n:"] + [f"{i}. {a}" for i, a in enumerate(actions, 1)]
    steps += ["", "Never paste the secret into this chat. When you are done, just tell me 'done'."]
    return "\n".join(steps)
