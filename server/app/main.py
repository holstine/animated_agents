from __future__ import annotations
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any
from datetime import datetime
from .schemas import StartRunRequest, StartRunResponse, RunStatus, RunEvent, MCPCallRequest, MCPCallResponse, Artifact
from .core import Bucket
from .managers import FilesManager, DBManager, CodeManager
from .agents import IngestAgent, AnalyzeCodeAgent, SummarizeAgent, ManagerOrchestratorAgent, try_load_dspy
from .storage import run_store
from .mcp import mcp

app = FastAPI(title="Mini Agent MCP Server", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

bucket = Bucket("default")
files = FilesManager()
db = DBManager()
code = CodeManager()
backend = try_load_dspy()

AGENTS: Dict[str, Any] = {
    "ingest": IngestAgent(bucket, files, db),
    "analyze_code": AnalyzeCodeAgent(bucket, files, code),
    "summarize": SummarizeAgent(bucket, backend),
    "demo_pipeline": ManagerOrchestratorAgent(
        IngestAgent(bucket, files, db),
        AnalyzeCodeAgent(bucket, files, code),
        SummarizeAgent(bucket, backend),
    ),
}

def _emit(run_id: str):
    def inner(ev: RunEvent):
        ev.run_id = run_id
        run_store.append(run_id, ev)
    return inner

@app.get("/agents")
def list_agents():
    return [{"name": a, "description": AGENTS[a].description} for a in AGENTS]

@app.get("/buckets/default")
def list_bucket():
    return [a.model_dump() for a in bucket.list()]

@app.post("/buckets/default/artifacts")
def add_text_artifact(name: str, text: str):
    art = Artifact(kind="text", name=name, data=text)
    bucket.put(art)
    return art

@app.post("/mcp/call", response_model=MCPCallResponse)
def mcp_call(req: MCPCallRequest):
    try:
        return MCPCallResponse(result=mcp.call(req.tool, req.params))
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.post("/runs", response_model=StartRunResponse)
def start_run(req: StartRunRequest):
    if req.agent not in AGENTS:
        raise HTTPException(status_code=404, detail=f"agent not found: {req.agent}")
    run_id = datetime.utcnow().strftime("%Y%m%d%H%M%S%f")
    run = RunStatus(run_id=run_id, agent=req.agent, started_at=datetime.utcnow(), events=[])
    run_store.create(run)
    emit = _emit(run_id)
    emit(RunEvent(run_id=run_id, who="system", type="start", message=f"Run started for {req.agent}", payload=req.inputs))
    try:
        outputs = AGENTS[req.agent].step(req.inputs, emit)
        run_store.finish(run_id, outputs)
    except Exception as e:
        run_store.finish(run_id, outputs={}, error=str(e))
        raise
    return StartRunResponse(run_id=run_id)

@app.get("/runs/{run_id}")
def get_run(run_id: str):
    try:
        return run_store.get(run_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="run not found")
