import os
from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI
from agent.state.sre_state import SREState
from agent.tools.prometheus_tool import query_prometheus
from agent.tools.loki_tool import query_loki
from agent.tools.rag_tool import search_knowledge_base

load_dotenv()

def triage_incident(state: SREState):
    """Analyze the incident and decide whether to use tools or give a diagnosis."""
    llm = ChatMistralAI(model="mistral-large-latest").bind_tools([query_prometheus, query_loki, search_knowledge_base])
    
    incident = state["incident"]
    messages = state.get("messages", [])
    
    if not messages:
        # Instruction for the Senior AI SRE
        prompt = f"""
        INVESTIGATION FOR: {incident.service}
        SYMPTOMS: {incident.symptoms}

        DOCKER RULES (USE THESE EXACTLY):
        1. FOR MEMORY: Query 'process_resident_memory_bytes{{job="worker-service"}}'
        2. FOR LATENCY LOGS: Query '{{service="auth-service"}} |= "latency_spike"'
        3. FOR ALL ERRORS: Query '{{service="auth-service"}} |= "error"'
        4. FOR RUNBOOKS/SOPs: Use the search_knowledge_base tool to find historic incidents or troubleshooting guides.

        GOAL:
        - Identify the exact RAM growth in MB from Prometheus.
        - Identify the exact 2.0s spikes from 'auth-service' logs.
        - Look up any relevant Runbook/SOP from the knowledge base using search_knowledge_base for the symptoms or component.
        - Once you have all info, say "INVESTIGATION COMPLETE" and stop calling tools.

        IF YOU RECEIVE DATA FROM A TOOL, DO NOT RUN THE EXACT SAME QUERY AGAIN. 
PRODUCE YOUR FINAL DIAGNOSIS & SAY "INVESTIGATION COMPLETE".

        """
        messages = [("user", prompt)]
    
    print(f"[DEBUG] Invoking LLM with {len(messages)} messages in history...")
    response = llm.invoke(messages)
    print("[DEBUG] LLM Diagnosis received:", response.content[:100] + "..." if response.content else "Tool Calls Triggered")
    
    return {
        "messages": [response],
        "next_step": "execute_tools" if response.tool_calls else "plan"
    }
