import json

from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage

from n8n_builder_agent.agent import BuilderAgent
from n8n_builder_agent.server import create_app

from conftest import API_KEY, VALID_WORKFLOW, ScriptedLLM, call


def test_http_api_full_round_trip(settings, fake_n8n):
    llm = ScriptedLLM([
        call("create_workflow", {"workflow_json": json.dumps(VALID_WORKFLOW), "change_summary": "Daily triage"}),
        AIMessage("Draft created."),
    ])
    agent = BuilderAgent(llm=llm, settings=settings, client_factory=fake_n8n.factory)
    http = TestClient(create_app(agent, service_token="s3cret"))
    headers = {"Authorization": "Bearer s3cret"}

    assert http.post("/threads").status_code == 401
    tid = http.post("/threads", headers=headers).json()["thread_id"]

    r = http.post(f"/threads/{tid}/messages", json={"text": "hello"}, headers=headers).json()
    assert "API key" in r["text"]  # onboarding

    r = http.post(f"/threads/{tid}/messages", json={"text": f"https://n8n.example.com {API_KEY}"}, headers=headers).json()
    assert "Connected" in r["text"]

    agent.graph.update_state(agent._config(tid), {"phase": "build"}, as_node="onboard")
    r = http.post(f"/threads/{tid}/messages", json={"text": "build it"}, headers=headers).json()
    assert r["pending_approval"]["type"] == "approve_workflow"

    r = http.post(f"/threads/{tid}/approval", json={"approved": True}, headers=headers).json()
    assert "wf1" in r["workflows"] and len(fake_n8n.workflows) == 1

    state = http.get(f"/threads/{tid}", headers=headers).json()
    assert state["phase"] == "build" and API_KEY not in json.dumps(state)


def test_connection_endpoint_reports_errors(settings, fake_n8n):
    agent = BuilderAgent(llm=ScriptedLLM([]), settings=settings, client_factory=fake_n8n.factory)
    http = TestClient(create_app(agent, service_token=""))
    r = http.post("/threads/t1/connection", json={"base_url": "https://n8n.example.com", "api_key": "wrong"})
    assert r.status_code == 400 and "401" in r.json()["detail"]
