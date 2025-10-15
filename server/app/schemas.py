from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional, Literal
from datetime import datetime
import uuid

def gen_id() -> str:
    return uuid.uuid4().hex

class Artifact(BaseModel):
    id: str = Field(default_factory=gen_id)
    kind: Literal["text","json","file","report"] = "text"
    name: str
    data: Any | None = None
    path: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class RunEvent(BaseModel):
    id: str = Field(default_factory=gen_id)
    run_id: str
    ts: datetime = Field(default_factory=datetime.utcnow)
    level: Literal["info","warn","error"] = "info"
    who: str
    type: str
    message: str
    payload: Dict[str, Any] = Field(default_factory=dict)

class StartRunRequest(BaseModel):
    agent: str
    inputs: Dict[str, Any] = Field(default_factory=dict)

class StartRunResponse(BaseModel):
    run_id: str

class RunStatus(BaseModel):
    run_id: str
    agent: str
    started_at: datetime
    finished_at: Optional[datetime] = None
    events: List[RunEvent]
    outputs: Dict[str, Any] = Field(default_factory=dict)
    state: Literal["running","done","error"] = "running"
    error: Optional[str] = None

class MCPCallRequest(BaseModel):
    tool: str
    params: Dict[str, Any] = Field(default_factory=dict)

class MCPCallResponse(BaseModel):
    result: Any
