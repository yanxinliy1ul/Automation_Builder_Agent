"""Example: embedding the n8n Solution Builder as one node of a host LangGraph platform.

The host graph routes automation requests to the `n8n_builder` node. Everything else
(RAG answers, other agents) stays in the host. Run:  python examples/host_langgraph.py
(uses a scripted LLM, so it runs without Azure credentials).

Integration rules (see README "Integration"):
1. Use a separate thread id namespace for the builder ("n8n-builder:<host thread id>"),
   because both graphs may share one checkpointer.
2. Do not persist the user's raw text before the builder has redacted secrets. Better:
   collect the n8n API key in a dedicated secure field of the UI and call builder.connect().
3. Show reply.pending_approval as Approve / Reject buttons and call builder.resume().
"""

from __future__ import annotations

from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, AnyMessage, HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

from n8n_builder_agent import BuilderAgent


class HostState(TypedDict, total=False):
    messages: Annotated[list[AnyMessage], add_messages]
    route: str
    pending_approval: dict | None


def build_host_graph(builder: BuilderAgent, checkpointer=None):
    def builder_thread(config: RunnableConfig) -> str:
        return f"n8n-builder:{config['configurable']['thread_id']}"

    def router(state: HostState, config: RunnableConfig) -> dict:
        # Replace with the host's own intent detection. Stay in the builder while a
        # builder conversation is active.
        text = str(state["messages"][-1].content).lower()
        active = bool(builder.state(builder_thread(config)).get("messages"))
        wants = any(w in text for w in ("automate", "automation", "workflow", "n8n"))
        return {"route": "n8n_builder" if active or wants else "rag"}

    def rag(state: HostState) -> dict:
        return {"messages": [AIMessage("(host RAG answer)")]}

    def n8n_builder(state: HostState, config: RunnableConfig) -> dict:
        reply = builder.chat(builder_thread(config), str(state["messages"][-1].content))
        return {"messages": [AIMessage(reply.text or "…")], "pending_approval": reply.pending_approval}

    graph = StateGraph(HostState)
    graph.add_node("router", router)
    graph.add_node("rag", rag)
    graph.add_node("n8n_builder", n8n_builder)
    graph.add_edge(START, "router")
    graph.add_conditional_edges("router", lambda s: s["route"], ["rag", "n8n_builder"])
    graph.add_edge("rag", END)
    graph.add_edge("n8n_builder", END)
    return graph.compile(checkpointer=checkpointer or MemorySaver())


if __name__ == "__main__":
    import sys

    sys.path.insert(0, "tests")
    from conftest import ScriptedLLM  # demo only

    builder = BuilderAgent(llm=ScriptedLLM([AIMessage("Tell me about the mailbox.")]))
    host = build_host_graph(builder)
    cfg = {"configurable": {"thread_id": "user-42"}}
    for text in ("What is our travel policy?", "I want to automate my tender mailbox"):
        out = host.invoke({"messages": [HumanMessage(text)]}, cfg)
        print(f"\nUSER: {text}\nHOST -> {out['route']}:\n{out['messages'][-1].content[:300]}")
