# OpsGraph: Agentic SRE & RCA Copilot
**End-to-End Walkthrough & Demo Guide**

This guide is meant to help you present OpsGraph to your team or stakeholders. It walks through the architecture, what each script does, and how the "magic" happens behind the scenes for the end-to-end incident pipeline.

---

## 1. The Core Architecture (The Brain)
"To manage the complex logic of an SRE investigating an incident, we use **LangGraph**. Instead of a simple straight-line script, LangGraph lets us create a state machine where different 'nodes' pass information back and forth. This allows the AI to loop, think, verify evidence, and ultimately make a decision."

**Script to show: [agent/graph.py](file:///Users/prarabdhapandey/Downloads/OPSGRaph/agent/graph.py)**
- Show them the [build_graph()](file:///Users/prarabdhapandey/Downloads/OPSGRaph/agent/graph.py#16-44) function.
- Explain the visual flow: [triage](file:///Users/prarabdhapandey/Downloads/OPSGRaph/agent/nodes/analyst.py#11-44) -> `tools` (looping) -> `planner` -> `executor` -> [postmortem](file:///Users/prarabdhapandey/Downloads/OPSGRaph/agent/nodes/postmortem.py#6-65).
- Highlight line 40: `interrupt_before=["executor"]`. Explain that this is the **Human-in-the-Loop** safeguard. The AI cannot touch production without a human typing `y`.

## 2. Shared Memory (The State)
"For an AI to mimic an SRE, it needs to remember the symptoms, the metrics it finds, and the plan it creates as it moves through the steps. We enforce strict data structures using Pydantic."

**Script to show: [agent/state/sre_state.py](file:///Users/prarabdhapandey/Downloads/OPSGRaph/agent/state/sre_state.py)**
- Show the [Incident](file:///Users/prarabdhapandey/Downloads/OPSGRaph/agent/state/sre_state.py#5-9) class (service, severity, symptoms).
- Show the [RemediationPlan](file:///Users/prarabdhapandey/Downloads/OPSGRaph/agent/state/sre_state.py#10-14) class (steps, risk_level, estimated_time). By forcing the LLM to output this Pydantic format, we guarantee we always get a structured, executable plan rather than just a wall of text.

## 3. The Triage & Analyst Engine (The Detective)
"When an incident starts, we don't just ask the AI 'what's wrong'. We give it an LLM bound with specialized observability tools. It looks at the symptoms and decides which monitoring system to query."

**Script to show: [agent/nodes/analyst.py](file:///Users/prarabdhapandey/Downloads/OPSGRaph/agent/nodes/analyst.py)**
- Show how the LLM is initialized with `.bind_tools([query_prometheus, query_loki, search_knowledge_base])`.
- Explain the Prompt (Docker Rules): We give the AI specific parameters it must check (Memory metrics, Latency logs) before it is legally allowed to finish the investigation.
- Explain the Loop: If the AI decides to call a tool, the graph returns `execute_tools` and routes back. It only moves to planning when it explicitly outputs `INVESTIGATION COMPLETE`.

## 4. The Tooling (The Eyes & Ears)
"An AI is only as smart as the data it can access. We wrote custom Python wrapper tools that allow the AI to directly hit the APIs of our monitoring stack."

**Scripts to show:**
- **[agent/tools/prometheus_tool.py](file:///Users/prarabdhapandey/Downloads/OPSGRaph/agent/tools/prometheus_tool.py)**: Queries the local Prom server for `cpu/ram` metrics and checks the 5-minute history to detect leaks.
- **[agent/tools/loki_tool.py](file:///Users/prarabdhapandey/Downloads/OPSGRaph/agent/tools/loki_tool.py)**: Queries Grafana Loki for direct application logs (e.g., searching for `latency_spike`).

## 5. Knowledge Base & RAG (The Memory)
"If the AI doesn't know how to fix something, it shouldn't guess. We implemented a Retrieval-Augmented Generation (RAG) pipeline using Chroma DB. It ingests our team's Markdown Runbooks."

**Scripts to show:**
- **[knowledge_base/ingest.py](file:///Users/prarabdhapandey/Downloads/OPSGRaph/knowledge_base/ingest.py)**: Show how it reads [.md](file:///Users/prarabdhapandey/Downloads/OPSGRaph/knowledge_base/redis_oom_runbook.md) files, chunks them, and embeds them using HuggingFace.
- **[agent/tools/rag_tool.py](file:///Users/prarabdhapandey/Downloads/OPSGRaph/agent/tools/rag_tool.py)**: Show the [search_knowledge_base](file:///Users/prarabdhapandey/Downloads/OPSGRaph/agent/tools/rag_tool.py#17-35) tool. When the AI sees symptoms like 'High Memory', it searches the vector DB and pulls exact runbook steps into its prompt context.
- **[knowledge_base/redis_oom_runbook.md](file:///Users/prarabdhapandey/Downloads/OPSGRaph/knowledge_base/redis_oom_runbook.md)**: Show the literal markdown file it is reading from.

## 6. Planning & Execution (The Hands)
"Once the AI knows the root cause, it generates a strict remediation plan. Because of our LangGraph checkpointing, it pauses execution and waits for a human."

**Scripts to show:**
- **[agent/nodes/planner.py](file:///Users/prarabdhapandey/Downloads/OPSGRaph/agent/nodes/planner.py)**: Show how we use `.with_structured_output(RemediationPlan)` so the LLM outputs a perfect JSON array of steps.
- **[main.py](file:///Users/prarabdhapandey/Downloads/OPSGRaph/main.py)**: Show lines 28-56. Explain how `sre_agent.get_state` checks if we hit the `executor` break point, prints the plan to the terminal, and waits for `input("Do you approve... (y/n)")`.
- **[agent/nodes/executor.py](file:///Users/prarabdhapandey/Downloads/OPSGRaph/agent/nodes/executor.py)**: If approved, this iterates through the plan. In a real environment, this is where we would inject the Kubernetes Python client to actually restart pods.

## 7. The Postmortem Generator (The Administrator)
"SREs hate writing Root Cause Analysis (RCA) documents. So, as the final step in the graph, we feed the entire incident timeline, metrics, and applied fix to an LLM to write the report for us."

**Script to show: [agent/nodes/postmortem.py](file:///Users/prarabdhapandey/Downloads/OPSGRaph/agent/nodes/postmortem.py)**
- Show the `system_prompt` structure (Executive Summary, Timeline, Root Cause, Action Items).
- Explain how it extracts only the essential conversation context (`conversation_summary[:3000]`) to avoid overloading the LLM context window.
- Show how it dynamically saves the output as a [.md](file:///Users/prarabdhapandey/Downloads/OPSGRaph/knowledge_base/redis_oom_runbook.md) file to the `postmortems/` directory.

---

## Live Demo Script (What to type on screen)

1. **Activate the environment:**
   `source venv/bin/activate`
2. **Launch the Demo Incident:**
   "I am going to trigger a fake CRITICAL incident where the worker-service is out of memory and users are complaining about latency."
   *(Show them [main.py](file:///Users/prarabdhapandey/Downloads/OPSGRaph/main.py) where the Incident Object is hardcoded)*
   `python main.py`
3. **Watch the Thinking:**
   "You can see the Agent Thought Process here. It tries Prometheus, it tries Loki. Then, it hits our RAG Database and pulls verbatim text from our Redis OOM runbook."
4. **Approve execution:**
   "The agent has paused. It generated a 10-step plan based on the runbook. I will type 'y' to approve it."
   *(Type `y` and hit Enter)*
5. **View the Postmortem:**
   "The agent executed the fix. Now, let's look at the Postmortem it just auto-generated."
   *(Open `postmortems/postmortem...md` and casually drop the mic).*
