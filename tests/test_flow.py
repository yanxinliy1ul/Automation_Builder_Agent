"""End-to-end flow through the graph with a scripted LLM and a fake n8n."""

import json

from langchain_core.messages import AIMessage

from n8n_builder_agent.agent import BuilderAgent

from conftest import API_KEY, VALID_WORKFLOW, ScriptedLLM, call


def make_agent(settings, fake_n8n, replies):
    llm = ScriptedLLM(replies)
    return BuilderAgent(llm=llm, settings=settings, client_factory=fake_n8n.factory), llm


def all_text_seen_by_llm(llm) -> str:
    return "\n".join(str(m.content) for batch in llm.seen for m in batch)


def test_onboarding_guides_step_by_step_without_llm(settings, fake_n8n):
    agent, llm = make_agent(settings, fake_n8n, [])
    reply = agent.chat("t1", "Hi, I want to automate my tender mailbox")
    assert "Step 1 – which n8n?" in reply.text and "API key" in reply.text
    assert llm.seen == []  # deterministic, no model call

    reply = agent.chat("t1", "https://n8n.example.com/home/workflows")
    assert "https://n8n.example.com" in reply.text and "Step 2" in reply.text


def test_wrong_key_shows_error_and_stays_in_onboarding(settings, fake_n8n):
    agent, _ = make_agent(settings, fake_n8n, [])
    wrong = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJvdGhlciJ9.d3JvbmctdGVzdC1rZXktdmFsdWU"
    reply = agent.chat("t1", f"https://n8n.example.com {wrong}")
    assert "401" in reply.text and agent.store.get("t1") is None


def test_key_never_reaches_llm_or_checkpoint(settings, fake_n8n):
    agent, llm = make_agent(settings, fake_n8n, [AIMessage("Great, tell me more about the mailbox.")])
    agent.chat("t1", "I want to sort tender e-mails into SharePoint folders every morning automatically")
    reply = agent.chat("t1", f"https://n8n.example.com/home {API_KEY}")
    assert "Connected" in reply.text
    assert "tell me more" in reply.text  # continued with the earlier request
    assert API_KEY not in all_text_seen_by_llm(llm)
    history = list(agent.graph.get_state_history(agent._config("t1")))
    assert all(API_KEY not in json.dumps(s.values, default=str) for s in history)


def test_full_flow_with_approvals(settings, fake_n8n):
    replies = [
        call("save_document", {"name": "qualification", "content": "# Qualification\nGate: passed (STATED)"}),
        call("request_phase_change", {"summary": "Tender mails are triaged daily."}),
        AIMessage("Understanding confirmed. Let's write the Task Card."),
        # specify: building is refused before the Task Card is confirmed
        call("create_workflow", {"workflow_json": json.dumps(VALID_WORKFLOW), "change_summary": "x"}),
        call("save_document", {"name": "task-card", "content": "# Task Card"}),
        call("request_phase_change", {"summary": "Task Card complete."}),
        # build
        call("list_credentials", {}),
        call("create_workflow", {"workflow_json": json.dumps(VALID_WORKFLOW), "change_summary": "Daily triage"}),
        AIMessage("Your draft is ready."),
    ]
    agent, llm = make_agent(settings, fake_n8n, replies)
    agent.connect("t1", "https://n8n.example.com", API_KEY)
    agent.chat("t1", "hello")  # welcome message

    r = agent.chat("t1", "Every morning I sort tender e-mails by hand into folders, it takes an hour.")
    assert r.pending_approval["type"] == "approve_phase"
    assert "qualification" in r.pending_approval["documents"]
    r = agent.resume("t1", approved=True)
    assert r.phase == "specify"

    r = agent.chat("t1", "ok, let's continue")
    tool_msgs = [m for m in agent.state("t1")["messages"] if getattr(m, "name", "") == "create_workflow"]
    assert "Build phase" in tool_msgs[0].content
    assert r.pending_approval["type"] == "approve_phase"
    r = agent.chat("t1", "yes")  # plain "yes" approves
    assert r.phase == "build"
    assert r.pending_approval["type"] == "approve_workflow"
    assert r.pending_approval["action"] == "create"
    assert not fake_n8n.workflows  # nothing written before approval

    r = agent.resume("t1", approved=True)
    assert len(fake_n8n.workflows) == 1  # written exactly once
    assert "wf1" in r.workflows and r.workflows["wf1"].endswith("/workflow/wf1")
    assert "draft is ready" in r.text


def test_rejected_change_writes_nothing(settings, fake_n8n):
    replies = [
        call("create_workflow", {"workflow_json": json.dumps(VALID_WORKFLOW), "change_summary": "Daily triage"}),
        AIMessage("Understood, what should change?"),
    ]
    agent, _ = make_agent(settings, fake_n8n, replies)
    agent.connect("t1", "https://n8n.example.com", API_KEY)
    agent.chat("t1", "hi")  # welcome message
    agent.graph.update_state(agent._config("t1"), {"phase": "build"}, as_node="onboard")
    r = agent.chat("t1", "build it")
    assert r.pending_approval
    r = agent.chat("t1", "no, the folder names are wrong")  # free text = reject with comment
    assert not fake_n8n.workflows and "what should change" in r.text


def test_secret_pasted_after_connect_is_removed(settings, fake_n8n):
    agent, llm = make_agent(settings, fake_n8n, [AIMessage("Please enter it in n8n instead.")])
    agent.connect("t1", "https://n8n.example.com", API_KEY)
    agent.chat("t1", "hi")
    token = "dapi" + "0123456789abcdef" * 2  # fake, built at runtime so secret scanners do not flag it
    agent.chat("t1", f"here is my databricks token {token}")
    assert token not in all_text_seen_by_llm(llm)


def test_production_address_is_refused_in_onboarding(settings, fake_n8n):
    agent, _ = make_agent(settings, fake_n8n, [])
    reply = agent.chat("t1", "https://i1.n8n.bosch.com/home/workflows")
    assert "Production" in reply.text and agent.store.pending_url("t1") is None


def test_development_connection_shows_environment(settings, fake_n8n):
    agent, _ = make_agent(settings, fake_n8n, [])
    reply = agent.chat("t1", f"https://i1-d.n8n.bosch.com/workflow/abc {API_KEY}")
    assert "Development" in reply.text and "0.03 EUR" in reply.text


def test_user_can_pick_environment_by_name(settings, fake_n8n):
    agent, _ = make_agent(settings, fake_n8n, [])
    reply = agent.chat("t1", "hello")
    assert "Sandbox" in reply.text and "Development" in reply.text
    reply = agent.chat("t1", "Development")
    assert "https://i1-d.n8n.bosch.com" in reply.text and "Step 2" in reply.text
    reply = agent.chat("t1", API_KEY)
    assert "Connected" in reply.text and "Development" in reply.text


def test_production_name_is_not_picked(settings, fake_n8n):
    agent, _ = make_agent(settings, fake_n8n, [])
    agent.chat("t1", "Production")
    assert agent.store.pending_url("t1") is None
