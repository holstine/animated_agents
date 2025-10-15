# Mini Agent MCP

A tiny, extensible agent framework (FastAPI) with **Buckets**, **Managers** (Files/DB/Code), homegrown **Agents**, and a minimal **MCP** bridge. Includes a kid-friendly UI using sprites + animations.

## Quickstart

### 1) Server
```bash
cd server
python -m venv .venv && source .venv/bin/activate
pip install -e .  # uses pyproject
uvicorn app.main:app --reload --port 8000
```

### 2) UI
```bash
cd ../ui
npm i
npm run dev
# open http://localhost:5173 (UI expects server at http://localhost:8000, set VITE_API otherwise)
```

## API
- `POST /runs` `{agent, inputs}` → `{run_id}`
- `GET /runs/{id}` → run status/events
- `GET /agents`
- `POST /mcp/call`

## Agents
- `ingest` → save files to /server/app/data/files and DB
- `analyze_code` → simple static analysis
- `summarize` → uses LLM backend (DSPy if available, else echo)
- `demo_pipeline` → ingest → analyze → summarize

## Notes
- Replace `mcp.MCPClient` internals to wire real MCP transport/tools.
- Add new managers by implementing `handle(action, **kwargs)`.
- Add agents by implementing `step(inputs, emit)`.
