from agent.graph import sre_agent
from agent.state.sre_state import Incident

def run_investigation():
    initial_state = {
        "incident": Incident(
            service="worker-service",
            severity="critical",
            symptoms=[
                "High Memory Usage detected by Prometheus in the last 10 minutes",
                "Users are complaining that the application is taking 2+ seconds to respond"
            ]
        ),
        "messages": [],
    }

    print("OpsGraph Interactive SRE: Investigating & Stabilizing...")
    
    config = {"configurable": {"thread_id": "3"}}
    
    final_output = sre_agent.invoke(initial_state, config=config)

    print("\n--- AGENT THOUGHT PROCESS ---")
    for msg in final_output["messages"]:
        msg_type = getattr(msg, "type", "unknown")
        print(f"[{msg_type.upper()}]: {msg.content}")
        
    state = sre_agent.get_state(config)
    
    if state.next and state.next[0] == "executor":
        print("\n" + "="*50)
        print(" PLAN REQUIRES APPROVAL ")
        print("="*50)
        plan = state.values.get("remediation_plan")
        if plan:
            for i, step in enumerate(plan.steps):
                print(f"{i+1}. {step}")
            print(f"Risk Level: {plan.risk_level}")
            print(f"Estimated Time: {plan.estimated_time}")
            
        user_input = input("\nDo you approve execution of this plan? (y/n): ")
        
        if user_input.lower() == 'y':
            print("\nExecuting plan...")
            final_output = sre_agent.invoke(None, config=config)
            
            for msg in final_output["messages"]:
                if getattr(msg, "name", "") == "executor":
                    print(f"[{getattr(msg, 'type', 'unknown').upper()}]: {msg.content}")
            
            print("\n System stabilized successfully!")
        else:
            print("\n Execution aborted by user.")
    else:
        print("\nAGENT SESSION COMPLETE")
        print("Closed without changes.")

if __name__ == "__main__":
    run_investigation()
