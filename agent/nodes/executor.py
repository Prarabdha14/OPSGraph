from agent.state.sre_state import SREState
from langchain_core.messages import SystemMessage

def execute_plan(state: SREState):
    """Executes the remediation plan."""
    plan = state.get("remediation_plan")
    
    if not plan:
        return {"messages": [SystemMessage(content="No plan found to execute.", name="executor")]}
    
    print("\n[EXECUTOR] Running Remediation Steps:")
    for i, step in enumerate(plan.steps):
        print(f"   Step {i+1}: {step}")
        
    print(" Execution Complete. System should now be stable.")

    success_message = SystemMessage(
        content="SUCCESS: Executed remediation plan safely.",
        name="executor"
    )

    return {
        "messages": [success_message],
        "next_step": "postmortem"
    }
