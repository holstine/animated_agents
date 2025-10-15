from __future__ import annotations
from typing import Dict, Any, List, Protocol, Optional
from pathlib import Path
from .schemas import Artifact, RunEvent

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

class Bucket:
    def __init__(self, name: str):
        self.name = name
        self._items: Dict[str, Artifact] = {}

    def put(self, artifact: Artifact) -> Artifact:
        self._items[artifact.id] = artifact
        return artifact

    def list(self) -> List[Artifact]:
        return list(sorted(self._items.values(), key=lambda a: a.created_at))

    def get(self, artifact_id: str) -> Optional[Artifact]:
        return self._items.get(artifact_id)

class Manager(Protocol):
    name: str
    def handle(self, action: str, **kwargs) -> Any: ...

class Agent(Protocol):
    name: str
    description: str
    def step(self, inputs: Dict[str, Any], emit) -> Dict[str, Any]: ...

class LLMBackend(Protocol):
    def generate(self, prompt: str) -> str: ...
