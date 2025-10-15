from __future__ import annotations
from typing import Dict
from datetime import datetime
from .schemas import RunStatus, RunEvent
from threading import RLock

class RunStore:
    def __init__(self):
        self._runs: Dict[str, RunStatus] = {}
        self._lock = RLock()

    def create(self, run: RunStatus):
        with self._lock:
            self._runs[run.run_id] = run

    def append(self, run_id: str, ev: RunEvent):
        with self._lock:
            self._runs[run_id].events.append(ev)

    def finish(self, run_id: str, outputs, error: str | None = None):
        with self._lock:
            run = self._runs[run_id]
            run.outputs = outputs or {}
            run.finished_at = datetime.utcnow()
            run.state = "error" if error else "done"
            run.error = error

    def get(self, run_id: str) -> RunStatus:
        return self._runs[run_id]

run_store = RunStore()
