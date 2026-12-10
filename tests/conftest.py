"""Test doubles: a scripted chat model and a fake n8n API (no network, no real LLM)."""

from __future__ import annotations

import json

import httpx
import pytest
from langchain_core.messages import AIMessage

from n8n_builder_agent.config import PROJECT_ROOT, Settings
from n8n_builder_agent.n8n_client import N8nClient

API_KEY = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ0ZXN0LXVzZXIifQ.c2lnbmF0dXJlLWZvci10ZXN0cw"


class ScriptedLLM:
    """Returns pre-written AIMessages in order; records what it was shown."""

    def __init__(self, replies: list[AIMessage]):
        self.replies = list(replies)
        self.seen: list[list] = []

    def bind_tools(self, tools):
        self.tool_names = [t.name for t in tools]
        return self

    def invoke(self, messages, *args, **kwargs):
        self.seen.append(messages)
        return self.replies.pop(0) if self.replies else AIMessage("(no more scripted replies)")


def call(name: str, args: dict, idx: int = 0) -> AIMessage:
    return AIMessage("", tool_calls=[{"name": name, "args": args, "id": f"{name}-{idx}"}])


class FakeN8n:
    """In-memory stand-in for the n8n public API."""

    def __init__(self, api_key: str = API_KEY):
        self.api_key = api_key
        self.workflows: dict[str, dict] = {}
        self.requests: list[httpx.Request] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if request.headers.get("X-N8N-API-KEY") != self.api_key:
            return httpx.Response(401, json={"message": "unauthorized"})
        path = request.url.path.removeprefix("/api/v1")
        if request.method == "GET" and path == "/workflows":
            return httpx.Response(200, json={"data": list(self.workflows.values())})
        if request.method == "POST" and path == "/workflows":
            body = json.loads(request.content)
            wid = f"wf{len(self.workflows) + 1}"
            self.workflows[wid] = {**body, "id": wid, "active": False}
            return httpx.Response(200, json=self.workflows[wid])
        if request.method == "GET" and path == "/credentials":
            return httpx.Response(200, json={"data": [{"id": "c1", "name": "SharePoint - team", "type": "microsoftSharePointOAuth2Api"}]})
        return httpx.Response(404, json={"message": "not found"})

    def factory(self, base_url: str, api_key: str) -> N8nClient:
        return N8nClient(base_url=base_url, api_key=api_key, transport=httpx.MockTransport(self.handler))


@pytest.fixture
def settings() -> Settings:
    return Settings(skills_dir=PROJECT_ROOT / "skills", templates_dir=PROJECT_ROOT / "templates")


@pytest.fixture
def fake_n8n() -> FakeN8n:
    return FakeN8n()


VALID_WORKFLOW = {
    "name": "Tender mail triage",
    "nodes": [
        {"name": "Every morning", "type": "n8n-nodes-base.scheduleTrigger", "typeVersion": 1.2,
         "position": [0, 0], "parameters": {}},
        {"name": "Keep relevant", "type": "n8n-nodes-base.filter", "typeVersion": 2,
         "position": [220, 0], "parameters": {}},
    ],
    "connections": {"Every morning": {"main": [[{"node": "Keep relevant", "type": "main", "index": 0}]]}},
    "settings": {"executionOrder": "v1"},
}
