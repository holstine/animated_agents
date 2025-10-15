from __future__ import annotations
from typing import Dict, Any, Callable
from importlib import import_module
from .core import Bucket, LLMBackend
from .schemas import Artifact, RunEvent
from .mcp import mcp

class EchoBackend:
    def generate(self, prompt: str) -> str:
        return f"[echo] {prompt[:400]}"

def try_load_dspy() -> LLMBackend:
    try:
        dspy = import_module("dspy")
        class DSPyBackend:
            def __init__(self):
                self.model = dspy.LM()
            def generate(self, prompt: str) -> str:
                return str(self.model(prompt))
        return DSPyBackend()
    except Exception:
        return EchoBackend()

class IngestAgent:
    name = "ingest"
    description = "Load files into a bucket and index to DB."
    def __init__(self, bucket: Bucket, files, db):
        self.bucket, self.files, self.db = bucket, files, db
    def step(self, inputs: Dict[str, Any], emit: Callable[[RunEvent], None]) -> Dict[str, Any]:
        files: Dict[str, str] = inputs.get("files", {})
        stored = []
        for name, text in files.items():
            out = self.files.handle("save", name=name, content=text.encode("utf-8"))
            art = Artifact(kind="file", name=name, path=out["path"])
            self.bucket.put(art)
            self.db.handle("insert_artifact", artifact=art)
            emit(RunEvent(run_id="", who=self.name, type="file_saved", message=f"Saved {name}", payload=out))
            stored.append(art.id)
        return {"artifact_ids": stored}

class AnalyzeCodeAgent:
    name = "analyze_code"
    description = "Analyze code files and produce reports."
    def __init__(self, bucket: Bucket, files, code):
        self.bucket, self.files, self.code = bucket, files, code
    def step(self, inputs: Dict[str, Any], emit: Callable[[RunEvent], None]) -> Dict[str, Any]:
        report_ids = []
        for art in self.bucket.list():
            if art.kind == "file" and art.path and art.name.endswith((".py",".js",".ts",".tsx",".java",".cpp",".rs",".go")):
                text = self.files.handle("read", path=art.path)
                analysis = self.code.handle("analyze", text=text)
                rep = Artifact(kind="report", name=f"{art.name}.report.json", data=analysis)
                self.bucket.put(rep)
                emit(RunEvent(run_id="", who=self.name, type="report", message=f"Analyzed {art.name}", payload=analysis))
                report_ids.append(rep.id)
        return {"report_ids": report_ids}

class SummarizeAgent:
    name = "summarize"
    description = "Summarize bucket contents via LLM backend and MCP helpers."
    def __init__(self, bucket: Bucket, backend: LLMBackend):
        self.bucket, self.backend = bucket, backend
    def step(self, inputs: Dict[str, Any], emit: Callable[[RunEvent], None]) -> Dict[str, Any]:
        title = inputs.get("title","code summary")
        title_up = mcp.call("text.upper", {"text": title})
        body = []
        for art in self.bucket.list():
            if art.kind in ("file","report"):
                body.append(f"- {art.name}")
        prompt = f"{title_up}\nPlease summarize the following items for a child:\n" + "\n".join(body)
        summary = self.backend.generate(prompt)
        summ = Artifact(kind="text", name="summary.txt", data=summary)
        self.bucket.put(summ)
        emit(RunEvent(run_id="", who=self.name, type="summary", message="Created summary", payload={"chars": len(summary)}))
        return {"summary_artifact_id": summ.id}

class ManagerOrchestratorAgent:
    name = "demo_pipeline"
    description = "Run ingest -> analyze -> summarize."
    def __init__(self, ingest: IngestAgent, analyze: AnalyzeCodeAgent, summarize: SummarizeAgent):
        self.ingest, self.analyze, self.summarize = ingest, analyze, summarize
    def step(self, inputs: Dict[str, Any], emit) -> Dict[str, Any]:
        r1 = self.ingest.step(inputs, emit)
        r2 = self.analyze.step({}, emit)
        r3 = self.summarize.step({"title": inputs.get("title","code summary")}, emit)
        return {"ingested": r1, "analyzed": r2, "summarized": r3}
