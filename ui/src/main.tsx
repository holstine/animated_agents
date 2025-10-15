import React from "react";
import { createRoot } from "react-dom/client";
import AgentPlayground from "./AgentPlayground";
import "./index.css";

createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <div className="max-w-5xl mx-auto py-6">
      <AgentPlayground />
    </div>
  </React.StrictMode>
);
