import dataclasses
import json

import httpx
import pytest
from langchain_core.messages import AIMessage

from n8n_builder_agent.agent import BuilderAgent
from n8n_builder_agent.docupedia import DocupediaClient, DocupediaError, html_to_text

from conftest import API_KEY, ScriptedLLM, call

BASE = "https://docs.example.com/confluence2"


class FakeDocupedia:
    def __init__(self):
        self.requests: list[httpx.Request] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        path = request.url.path
        if path.endswith("/rest/api/content/search"):
            return httpx.Response(200, json={"results": [
                {"id": "101", "title": "n8n | Getting started", "space": {"key": "N8N"},
                 "_links": {"webui": "/display/N8N/Getting+started"}}]})
        if path.endswith("/rest/api/content/101"):
            return httpx.Response(200, json={
                "id": "101", "title": "n8n | Getting started", "space": {"key": "N8N"},
                "version": {"when": "2026-12-10"}, "_links": {"webui": "/display/N8N/Getting+started"},
                "body": {"storage": {"value": "<h1>Access</h1><p>Request access in the &amp; portal.</p>"}}})
        if path.endswith("/rest/api/content/202"):
            return httpx.Response(200, json={"id": "202", "title": "Secret HR", "space": {"key": "HR"},
                                             "body": {"storage": {"value": "<p>confidential</p>"}}})
        return httpx.Response(404)

    def client(self, token: str = "") -> DocupediaClient:
        return DocupediaClient(BASE, ("N8N",), token, transport=httpx.MockTransport(self.handler))


def test_search_is_limited_to_allowed_spaces_and_escapes_quotes():
    fake = FakeDocupedia()
    results = fake.client().search('access" OR space="HR')
    cql = fake.requests[-1].url.params["cql"]
    assert 'space in ("N8N")' in cql
    assert cql.count('"') == 4  # only the quotes we added
    assert results[0]["url"] == f"{BASE}/display/N8N/Getting+started"


def test_read_page_outside_allowed_space_is_refused():
    fake = FakeDocupedia()
    assert "Request access in the & portal." in fake.client().read_page("101")["text"]
    with pytest.raises(DocupediaError):
        fake.client().read_page("202")
    with pytest.raises(DocupediaError):
        fake.client().read_page("../../admin")


def test_token_sent_as_bearer_and_hidden_from_repr():
    fake = FakeDocupedia()
    client = fake.client(token="pat-123")
    client.search("access")
    assert fake.requests[-1].headers["Authorization"] == "Bearer pat-123"
    assert "pat-123" not in repr(client)
    fake.client().search("access")
    assert "Authorization" not in fake.requests[-1].headers


def test_disabled_without_spaces():
    with pytest.raises(DocupediaError):
        DocupediaClient(BASE, ()).search("x")


def test_html_to_text():
    assert html_to_text("<p>a</p><style>x{}</style><p>b &lt;c&gt;</p>") == "a\nb <c>"


def test_agent_uses_docupedia_tool_with_per_thread_token(settings, fake_n8n):
    fake = FakeDocupedia()
    settings = dataclasses.replace(settings, docupedia_base_url=BASE, docupedia_spaces=("N8N",), docupedia_token="svc")
    llm = ScriptedLLM([call("search_docupedia", {"keywords": "get access"}), AIMessage("See Getting started.")])
    agent = BuilderAgent(llm=llm, settings=settings, client_factory=fake_n8n.factory)
    agent.docupedia_transport = httpx.MockTransport(fake.handler)
    agent.connect("t1", "https://n8n.example.com", API_KEY)
    agent.set_docupedia_token("t1", "user-pat")
    agent.chat("t1", "hi")
    reply = agent.chat("t1", "How do I get access to n8n?")
    assert "Getting started" in reply.text
    assert fake.requests[-1].headers["Authorization"] == "Bearer user-pat"
    tool_out = [m for m in agent.state("t1")["messages"] if getattr(m, "name", "") == "search_docupedia"][0]
    assert json.loads(tool_out.content)[0]["id"] == "101"
