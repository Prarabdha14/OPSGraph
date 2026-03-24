from langchain_mistralai import ChatMistralAI
from agent.state.sre_state import SREState, RemediationPlan

def plan_remediation(state: SREState):
    """Create a step-by-step technical plan to fix the system."""
    llm = ChatMistralAI(model="mistral-large-latest").with_structured_output(RemediationPlan)
    
    messages = state["messages"]
    system_prompt = """
    You are a Senior Site Reliability Engineer. 
    Based on the investigation history provided, create a technical remediation plan.
    """
    
    planning_trigger = ("user", "Based on the investigation above, please generate the structured remediation plan now.")
    
    full_history = [("system", system_prompt)] + messages + [planning_trigger]
    
    plan = llm.invoke(full_history)
    
    return {
        "remediation_plan": plan,
        "next_step": "approve" 
    }
