#  OpsGraph — Agentic SRE & RCA Copilot

OpsGraph is an **Autonomous Site Reliability Engineering (SRE) and Root Cause Analysis (RCA) Copilot**. It is designed to detect system incidents, autonomously gather evidence across logs and metrics, form verified hypotheses, propose or execute remediations securely, and generate postmortems automatically.

## Architecture Overview

OpsGraph leverages a **LangGraph-based Directed Acyclic Graph (DAG)** workflow, enabling it to execute complex reasoning loops in a stateful manner.

### The Core Reasoning Nodes

1.  **`triage` Node** - The Incident Trigger entry point. Monitors Prometheus alerts and generates initial hypotheses.
2.  **[tools](cci:1://file:///Users/prarabdhapandey/Downloads/OPSGRaph/agent/graph.py:16:0-43:39) Node** - Executes automated evidence checks:
    *   `query_prometheus`: Scrapes infrastructure metrics.
    *   `query_loki`: Deciphers service connection logs.
    *   `search_knowledge_base`: Retrieves corporate runbooks from Chroma DB.
3.  **`planner` Node** - Drafts a safe Remediation Plan conforming to safety policies.
4.  **`executor` Node** - *[Human-Interrupt Controlled]* applies approved safe script fixes (e.g., container restarts, key evictions).
5.  **`postmortem` Node** - Translates action logs into standard Markdown documentation immediately after resolution.

## The Chaos Sandbox Environment

To test and train the Copilot, this repository includes highly customized **Flawed Microservices** running inside `/sandbox/services/`:

*    **`api-service` (The Gateway)**: Orchestrates external requests and amplifies downstream connection bottlenecks to test Upstream resilience.
*    **`auth-service` (The Security Layer)**: Houses randomized artificial latency triggers and rejection flags that simulate performance regression attacks.
*    **`worker-service` (The heavy operator)**: Houses heavy computations triggered with artificial **Memory Leaks** inside globally cached loops to trigger OOM (Out Of Memory) states.

## The RAG Layer (Retrieval-Augmented Generation)

When handling complex incidents, OpsGraph cannot just guess answers; it reads your local setup:

1.  **Runbooks** (Markdown format) are stored inside `/knowledge_base/`.
2.  **`knowledge_base/ingest.py`** executes:
    *   **Document splitting** into 500-character segments via `RecursiveCharacterTextSplitter`.
    *   **Vectorization** using HuggingFace models (`all-MiniLM-L6-v2`).
    *   **Storage** inside speed metrics **Chroma DB**.
3.  During downtime, the AI pulls related runbook data right into the prompt, guaranteeing fixing plans remain **specific to your system commands**.

## Quickstart Guide

### 1. Prerequisites
Ensure you have Python configured and your environment variables initialized:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r sandbox/services/worker-service/requirements.txt  # Repeat for ALL apps
