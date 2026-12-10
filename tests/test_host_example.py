import sys
from pathlib import Path

from langchain_core.messages import AIMessage, HumanMessage

from n8n_builder_agent.agent import BuilderAgent

from conftest import API_KEY, ScriptedLLM

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from host_langgraph import build_host_graph  # noqa: E402


def test_host_routes_to_builder_and_keeps_threads_separate(settings, fake_n8n):
    builder = BuilderAgent(llm=ScriptedLLM([AIMessage("Tell me about the mailbox.")]),
                           settings=settings, client_factory=fake_n8n.factory)
    host = build_host_graph(builder)
    cfg = {"configurable": {"thread_id": "user-42"}}

    out = host.invoke({"messages": [HumanMessage("What is our travel policy?")]}, cfg)
    assert out["route"] == "rag"

    out = host.invoke({"messages": [HumanMessage("I want to automate my tender mailbox")]}, cfg)
    assert out["route"] == "n8n_builder" and "Step 1" in out["messages"][-1].content

    # stays in the builder during onboarding, even without the trigger words
    builder.connect("n8n-builder:user-42", "https://n8n.example.com", API_KEY)
    out = host.invoke({"messages": [HumanMessage("hello again")]}, cfg)
    assert out["route"] == "n8n_builder" and "Connected" in out["messages"][-1].content
    assert builder.state("user-42") == {}  # builder state lives under its own namespace
