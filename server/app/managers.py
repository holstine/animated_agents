from __future__ import annotations
from typing import Any, Dict, List
from pathlib import Path
import json, sqlite3, re
from .core import DATA_DIR
from .schemas import Artifact

class FilesManager:
    name = "files"
    def __init__(self, base: Path | None = None):
        self.base = (base or DATA_DIR / "files")
        self.base.mkdir(parents=True, exist_ok=True)

    def handle(self, action: str, **kwargs) -> Any:
        if action == "save":
            content: bytes = kwargs["content"]
            name: str = kwargs["name"]
            path = self.base / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
            return {"path": str(path)}
        if action == "read":
            path = Path(kwargs["path"])
            return path.read_text(encoding="utf-8")
        if action == "list":
            return [str(p) for p in self.base.rglob("*") if p.is_file()]
        raise ValueError(f"unknown action for FilesManager: {action}")

class DBManager:
    name = "db"
    def __init__(self, db_path: Path | None = None):
        self.db_path = str((db_path or DATA_DIR / "app.sqlite3"))
        self._init()

    def _init(self):
        with sqlite3.connect(self.db_path) as c:
            c.execute("create table if not exists artifacts (id text primary key, name text, kind text, data text, path text, created_at text)")
            c.commit()

    def handle(self, action: str, **kwargs) -> Any:
        if action == "insert_artifact":
            a: Artifact = kwargs["artifact"]
            row = (a.id, a.name, a.kind, json.dumps(a.data) if a.data is not None else None, a.path, a.created_at.isoformat())
            with sqlite3.connect(self.db_path) as c:
                c.execute("insert into artifacts values (?,?,?,?,?,?)", row)
                c.commit()
            return {"ok": True, "id": a.id}
        if action == "list_artifacts":
            with sqlite3.connect(self.db_path) as c:
                cur = c.execute("select id,name,kind,data,path,created_at from artifacts order by created_at asc")
                rows = cur.fetchall()
                return [ {"id":r[0],"name":r[1],"kind":r[2],"data":json.loads(r[3]) if r[3] else None,"path":r[4],"created_at":r[5]} for r in rows ]
        raise ValueError(f"unknown action for DBManager: {action}")

class CodeManager:
    name = "code"
    def handle(self, action: str, **kwargs) -> Any:
        if action == "analyze":
            text: str = kwargs["text"]
            lines = text.splitlines()
            long_lines = [i+1 for i,l in enumerate(lines) if len(l) > 120]
            todos = [i+1 for i,l in enumerate(lines) if "TODO" in l]
            keywords = { k: len(re.findall(rf"\b{k}\b", text)) for k in ["def","class","import","for","if","try"] }
            return {"lines": len(lines), "long_lines": long_lines, "todos": todos, "keywords": keywords}
        raise ValueError(f"unknown action for CodeManager: {action}")
