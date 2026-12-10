"""The LangGraph state machine.

    START ─┬─ not connected ──> onboard ──> END          (deterministic guide, no LLM)
           ├─ just connected ─> welcome ─┬─> END
           │                            └─> agent       (if the user already described a need)
           └─ connected ──────> agent <──> tools ──> END
                                            └─ interrupt() for approvals
"""

from __future__ import annotations

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.runnables import RunnableConfig
from langgraph.errors import GraphInterrupt
from langgraph.graph import END, START, StateGraph

from .onboarding import REDACTED, ConnectionStore, connected_message, onboarding_message
from .prompts import system_prompt
from .skills import SkillLibrary
from .state import AgentState
from .tools import APPROVAL_TOOLS, ToolContext, make_tools


def _thread_id(config: RunnableConfig) -> str:
    return str(config.get("configurable", {}).get("thread_id", "default"))


def build_graph(llm, skills: SkillLibrary, store: ConnectionStore, checkpointer=None, docupedia=None):
    """docupedia: optional callable thread_id -> DocupediaClient | None (read-only knowledge lookup)."""
    tool_schemas = make_tools(ToolContext(skills=skills, state={}, client=None))
    model = llm.bind_tools(tool_schemas)

    def route_start(state: AgentState, config: RunnableConfig) -> str:
        if store.get(_thread_id(config)) is None:
            return "onboard"
        if state.get("just_connected"):
            return "welcome"
        return "agent"

    def onboard(state: AgentState, config: RunnableConfig) -> dict:
        pending = store.pending_url(_thread_id(config))
        return {
            "messages": [AIMessage(onboarding_message(pending, state.get("connect_error")))],
            "connect_error": None,
        }

    def welcome(state: AgentState) -> dict:
        return {
            "phase": state.get("phase") or "understand",  # a reconnect keeps the progress
            "just_connected": False,
            "messages": [AIMessage(connected_message(state["connection"]))],
        }

    def after_welcome(state: AgentState) -> str:
        # Continue right away if the user described a need before connecting.
        described = [
            m for m in state["messages"]
            if isinstance(m, HumanMessage) and len(str(m.content).replace(REDACTED, "").split()) > 6
        ]
        return "agent" if described else END

    def agent(state: AgentState) -> dict:
        messages = [SystemMessage(system_prompt(state, skills)), *state["messages"]]
        return {"messages": [model.invoke(messages)]}

    def after_agent(state: AgentState) -> str:
        last = state["messages"][-1]
        return "tools" if isinstance(last, AIMessage) and last.tool_calls else END

    def tools(state: AgentState, config: RunnableConfig) -> dict:
        tid = _thread_id(config)
        ctx = ToolContext(skills=skills, state=state, client=store.get(tid), docupedia=docupedia(tid) if docupedia else None)
        by_name = {t.name: t for t in make_tools(ctx)}
        calls = state["messages"][-1].tool_calls
        approval_seen = False
        results = []
        for call in calls:
            name = call["name"]
            if name in APPROVAL_TOOLS:
                if approval_seen:  # a resumed node re-runs from the start; one approval per turn keeps it idempotent
                    results.append(ToolMessage("Only one change per step. Call this again after the previous one.",
                                               tool_call_id=call["id"], name=name))
                    continue
                approval_seen = True
            try:
                output = by_name[name].invoke(call["args"]) if name in by_name else f"Unknown tool {name}."
            except GraphInterrupt:
                raise  # approval pause: let LangGraph handle it
            except Exception as exc:  # noqa: BLE001 – report tool errors to the model
                output = f"Error: {exc}"
            results.append(ToolMessage(str(output), tool_call_id=call["id"], name=name))
        return {"messages": results, **ctx.updates}

    graph = StateGraph(AgentState)
    graph.add_node("onboard", onboard)
    graph.add_node("welcome", welcome)
    graph.add_node("agent", agent)
    graph.add_node("tools", tools)
    graph.add_conditional_edges(START, route_start, ["onboard", "welcome", "agent"])
    graph.add_edge("onboard", END)
    graph.add_conditional_edges("welcome", after_welcome, ["agent", END])
    graph.add_conditional_edges("agent", after_agent, ["tools", END])
    graph.add_edge("tools", "agent")
    return graph.compile(checkpointer=checkpointer)
