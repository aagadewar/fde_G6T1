"""FastAPI app: the front door the ops console (React) talks to.

Run locally: `uv run sdc-api`  ->  http://localhost:8000/docs
"""

import uuid

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langgraph.types import Command

from sdc import __version__
from sdc.agent.graph import build_graph, run_config
from sdc.api.schemas import DecisionRequest, HealthResponse, RunResponse
from sdc.config import get_settings
from sdc.domain.models import TradeBreak
from sdc.mock import systems
from sdc.observability.logging import configure_logging


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="Settlement Desk Copilot", version=__version__)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    # In-memory checkpointer: runs are lost on restart. Swap for AgentCore Memory /
    # a durable checkpointer in Sprint 3.
    graph = build_graph()

    def _to_response(run_id: str) -> RunResponse:
        snapshot = graph.get_state(run_config(run_id))
        values = snapshot.values
        if not values:
            raise HTTPException(status_code=404, detail="run not found")
        status = "awaiting_approval" if snapshot.interrupts else values.get("status", "unknown")
        return RunResponse(
            run_id=run_id,
            status=status,
            trade_break=values["trade_break"],
            triage=values.get("triage"),
            proposal=values.get("proposal"),
            citations=values.get("citations", []),
            audit=values.get("audit", []),
        )

    @app.get("/api/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        return HealthResponse(version=__version__, env=settings.env)

    @app.get("/api/breaks", response_model=list[TradeBreak])
    def list_breaks() -> list[TradeBreak]:
        return systems.list_breaks()

    @app.post("/api/breaks/{break_id}/runs", response_model=RunResponse, status_code=201)
    def start_run(break_id: str) -> RunResponse:
        brk = systems.get_break(break_id)
        if not brk:
            raise HTTPException(status_code=404, detail="break not found")
        run_id = str(uuid.uuid4())
        graph.invoke({"trade_break": brk, "audit": []}, run_config(run_id))
        return _to_response(run_id)

    @app.get("/api/runs/{run_id}", response_model=RunResponse)
    def get_run(run_id: str) -> RunResponse:
        return _to_response(run_id)

    @app.post("/api/runs/{run_id}/decision", response_model=RunResponse)
    def decide(run_id: str, body: DecisionRequest) -> RunResponse:
        snapshot = graph.get_state(run_config(run_id))
        if not snapshot.values:
            raise HTTPException(status_code=404, detail="run not found")
        if not snapshot.interrupts:
            raise HTTPException(status_code=409, detail="run is not awaiting approval")
        graph.invoke(Command(resume=body.model_dump(exclude_none=True)), run_config(run_id))
        return _to_response(run_id)

    return app


app = create_app()


def run() -> None:
    configure_logging()
    uvicorn.run("sdc.api.main:app", host="0.0.0.0", port=8000, reload=True)  # noqa: S104
