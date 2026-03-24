from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver
from agent.state.sre_state import SREState
from agent.nodes.analyst import triage_incident
from agent.nodes.planner import plan_remediation
from agent.nodes.executor import execute_plan
from agent.nodes.postmortem import generate_postmortem
from langchain_core.messages import ToolMessage
from agent.tools.prometheus_tool import query_prometheus
from agent.tools.loki_tool import query_loki
from agent.tools.rag_tool import search_knowledge_base

tools = [query_prometheus, query_loki, search_knowledge_base]
tool_map = {tool.name: tool for tool in tools}

def execute_tools(state: SREState):
    """Custom Tool Node ensuring tool_call_id is correctly routed back to Mistral"""
    last_message = state["messages"][-1]
    
    print("\n[DEBUG] INCOMING TOOL CALLS:", getattr(last_message, "tool_calls", []))
    
    tool_responses = []
    if hasattr(last_message, "tool_calls"):
        for call in last_message.tool_calls:
            print(f"[DEBUG] Executing tool: {call['name']}...")
            tool = tool_map.get(call["name"])
            if tool:
                try:
                    result = tool.invoke(call["args"])
                    print(f"[DEBUG] Tool {call['name']} finished.")
                    tool_responses.append(
                        ToolMessage(
                            content=str(result),
                            name=call["name"],
                            tool_call_id=call["id"]
                        )
                    )
                except Exception as e:
                    print(f"[DEBUG] Tool {call['name']} raised error: {e}")
                    tool_responses.append(ToolMessage(content=f"Error: {e}", name=call["name"], tool_call_id=call["id"]))
    
    print("[DEBUG] All tools executed. Returning responses.")
    return {"messages": tool_responses}

def build_graph():
    workflow = StateGraph(SREState)

    workflow.add_node("triage", triage_incident)
    workflow.add_node("tools", execute_tools)
    workflow.add_node("planner", plan_remediation)
    workflow.add_node("executor", execute_plan)
    workflow.add_node("postmortem", generate_postmortem)

    workflow.set_entry_point("triage")

    def should_continue(state: SREState):
        last_message = state["messages"][-1]
        if last_message.tool_calls:
            return "tools"
        return "planner"

    workflow.add_conditional_edges("triage", should_continue)
    
    workflow.add_edge("tools", "triage")
    workflow.add_edge("planner", "executor") 
    workflow.add_edge("executor", "postmortem")
    workflow.add_edge("postmortem", END)

    memory = MemorySaver()
    return workflow.compile(checkpointer=memory, interrupt_before=["executor"])

sre_agent = build_graph()
