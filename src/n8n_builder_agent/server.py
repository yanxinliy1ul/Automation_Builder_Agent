"""HTTP API around BuilderAgent, for host platforms that are not Python or run the agent as a service.

Run:  uvicorn n8n_builder_agent.server:app --port 8000
"""

from __future__ import annotations

import hmac
import os
import uuid
from dataclasses import asdict

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel

from .agent import BuilderAgent
from .n8n_client import N8nError


class MessageIn(BaseModel):
    text: str


class ApprovalIn(BaseModel):
    approved: bool
    comment: str = ""


class ConnectionIn(BaseModel):
    base_url: str
    api_key: str


def create_app(agent: BuilderAgent | None = None, service_token: str | None = None) -> FastAPI:
    app = FastAPI(title="n8n Solution Builder", version="0.1.0")
    state = {"agent": agent}
    token = os.getenv("SERVICE_TOKEN", "") if service_token is None else service_token

    def get_agent() -> BuilderAgent:
        if state["agent"] is None:
            state["agent"] = BuilderAgent()
        return state["agent"]

    def check_token(authorization: str = Header(default="")) -> None:
        if token and not hmac.compare_digest(authorization, f"Bearer {token}"):
            raise HTTPException(status_code=401, detail="Invalid service token")

    auth = [Depends(check_token)]

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    @app.post("/threads", dependencies=auth)
    def new_thread() -> dict:
        return {"thread_id": str(uuid.uuid4())}

    @app.post("/threads/{thread_id}/messages", dependencies=auth)
    def send_message(thread_id: str, body: MessageIn) -> dict:
        return asdict(get_agent().chat(thread_id, body.text))

    @app.post("/threads/{thread_id}/approval", dependencies=auth)
    def answer_approval(thread_id: str, body: ApprovalIn) -> dict:
        return asdict(get_agent().resume(thread_id, body.approved, body.comment))

    @app.post("/threads/{thread_id}/connection", dependencies=auth)
    def connect(thread_id: str, body: ConnectionIn) -> dict:
        try:
            return get_agent().connect(thread_id, body.base_url, body.api_key)
        except N8nError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from None

    @app.get("/threads/{thread_id}", dependencies=auth)
    def thread_state(thread_id: str) -> dict:
        values = get_agent().state(thread_id)
        return {
            "phase": values.get("phase"),
            "use_case": values.get("use_case"),
            "connection": values.get("connection"),
            "documents": values.get("artifacts", {}),
            "workflows": values.get("workflows", {}),
        }

    return app


app = create_app()
