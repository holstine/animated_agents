import React, { useEffect, useMemo, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Card, CardContent, Button } from "./ui";

type RunEvent = {
  id: string; run_id: string; ts: string; level: string;
  who: string; type: string; message: string; payload: Record<string, any>;
};

type RunStatus = {
  run_id: string; agent: string; started_at: string;
  finished_at?: string; events: RunEvent[];
  outputs: Record<string, any>; state: "running"|"done"|"error"; error?: string;
};

const Sprite: React.FC<{emoji:string; label:string; x:number; y:number}> = ({emoji,label,x,y}) => (
  <motion.div
    className="absolute flex flex-col items-center text-center select-none"
    initial={{ scale: 0.8, opacity: 0 }}
    animate={{ scale: 1, opacity: 1, x, y }}
    transition={{ type: "spring", stiffness: 200, damping: 18 }}
  >
    <div className="text-4xl">{emoji}</div>
    <div className="text-xs mt-1 bg-white/80 rounded-xl px-2 py-0.5 shadow">{label}</div>
  </motion.div>
);

const PathDot: React.FC<{x:number;y:number;active?:boolean}> = ({x,y,active}) => (
  <motion.div
    className="absolute w-2 h-2 rounded-full bg-black/60"
    initial={{ opacity: 0.2 }}
    animate={{ opacity: active ? 1 : 0.35, scale: active ? 1.2 : 1 }}
    style={{ left: x, top: y }}
  />
);

const API = (path: string) => (import.meta.env.VITE_API || "http://localhost:8000") + path;

const useStartRun = () => {
  const [runId, setRunId] = useState<string | null>(null);
  const start = async (agent: string, inputs: any) => {
    try {
      const res = await fetch(API("/runs"), { method:"POST", headers:{ "Content-Type":"application/json" }, body: JSON.stringify({ agent, inputs }) });
      if (!res.ok) throw new Error(await res.text());
      const json = await res.json(); setRunId(json.run_id);
    } catch {
      setRunId("DEMO");
    }
  };
  return { runId, start };
};

const useRunPoll = (runId: string | null) => {
  const [status, setStatus] = useState<RunStatus | null>(null);
  useEffect(() => {
    if (!runId) return;
    if (runId === "DEMO") {
      const now = new Date().toISOString();
      const events: RunEvent[] = [
        { id:"1", run_id:"DEMO", ts: now, level:"info", who:"system", type:"start", message:"Run started for demo_pipeline", payload:{} },
        { id:"2", run_id:"DEMO", ts: now, level:"info", who:"ingest", type:"file_saved", message:"Saved hello.py", payload:{} },
        { id:"3", run_id:"DEMO", ts: now, level:"info", who:"analyze_code", type:"report", message:"Analyzed hello.py", payload:{lines:3} },
        { id:"4", run_id:"DEMO", ts: now, level:"info", who:"summarize", type:"summary", message:"Created summary", payload:{chars:42} },
      ];
      setStatus({ run_id:"DEMO", agent:"demo_pipeline", started_at: now, events, outputs:{}, state:"done" });
      return;
    }
    let timer: any;
    const tick = async () => {
      const res = await fetch(API(`/runs/${runId}`));
      if (res.ok) {
        const json = await res.json(); setStatus(json);
        if (json.state !== "running") clearInterval(timer);
      }
    };
    tick();
    timer = setInterval(tick, 500);
    return () => clearInterval(timer);
  }, [runId]);
  return status;
};

const EventRow: React.FC<{ev: RunEvent}> = ({ev}) => (
  <div className="grid grid-cols-12 gap-2 text-xs py-1">
    <div className="col-span-2">{new Date(ev.ts).toLocaleTimeString()}</div>
    <div className="col-span-2">{ev.who}</div>
    <div className="col-span-2">{ev.type}</div>
    <div className="col-span-6 truncate">{ev.message}</div>
  </div>
);

const AgentPlayground: React.FC = () => {
  const { runId, start } = useStartRun();
  const status = useRunPoll(runId);
  const [title, setTitle] = useState("Our Code Adventure");
  const [code, setCode] = useState('print("Hello, world!")\n# TODO: learn loops');

  const dots = useMemo(() => {
    return [
      {x: 40, y: 120},
      {x: 200, y: 120},
      {x: 360, y: 120},
      {x: 520, y: 120},
      {x: 680, y: 120},
    ];
  }, []);

  const activeIndex = useMemo(() => {
    const t = status?.events?.slice(-1)[0]?.who;
    if (t === "ingest") return 1;
    if (t === "analyze_code") return 2;
    if (t === "summarize") return 3;
    return 0;
  }, [status]);

  return (
    <div className="p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Agent Playground</h1>
        <div className="flex gap-2">
          <Button onClick={() => start("demo_pipeline", { title, files: { "hello.py": code } })}>Start Demo</Button>
          <Button className="bg-gray-800" onClick={() => start("ingest", { files: { "hello.py": code } })}>Ingest Only</Button>
        </div>
      </div>

      <div className="grid md:grid-cols-2 gap-4">
        <Card className="relative h-56 overflow-hidden">
          <CardContent className="h-full">
            <div className="absolute inset-0">
              {dots.map((d, i) => <PathDot key={i} x={d.x} y={d.y} active={i===activeIndex} />)}
            </div>
            <Sprite emoji="👩‍💻" label="Agent" x={40} y={120}/>
            <Sprite emoji="📄" label="Files" x={200} y={120}/>
            <Sprite emoji="🧠" label="Code Manager" x={360} y={120}/>
            <Sprite emoji="🧰" label="MCP" x={520} y={120}/>
            <Sprite emoji="🪣" label="Bucket" x={680} y={120}/>
            <AnimatePresence>
              {status?.events?.map((ev, idx) => (
                <motion.div
                  key={ev.id}
                  className="absolute text-2xl"
                  initial={{ x: 40, y: 120, opacity: 0 }}
                  animate={{ x: dots[Math.min(idx, dots.length-1)].x, y: dots[Math.min(idx, dots.length-1)].y, opacity: 1 }}
                  transition={{ duration: 0.5 }}
                >✨</motion.div>
              ))}
            </AnimatePresence>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4 space-y-3">
            <div className="text-sm">Title</div>
            <input className="w-full border rounded p-2" value={title} onChange={e=>setTitle(e.target.value)} />
            <div className="text-sm">Code</div>
            <textarea className="w-full h-28 border rounded p-2 font-mono text-sm" value={code} onChange={e=>setCode(e.target.value)} />
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardContent className="p-4">
          <div className="text-sm font-semibold mb-2">Event Timeline</div>
          <div className="border rounded p-2 max-h-56 overflow-auto bg-white/60">
            {status?.events?.map(ev => <EventRow key={ev.id} ev={ev} />)}
            {!status && <div className="text-xs text-gray-500">No run yet. Click “Start Demo”.</div>}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardContent className="p-4">
          <div className="text-sm font-semibold mb-2">Outputs</div>
          <pre className="text-xs bg-black/5 p-2 rounded">{JSON.stringify(status?.outputs ?? {}, null, 2)}</pre>
        </CardContent>
      </Card>
    </div>
  );
};

export default AgentPlayground;
