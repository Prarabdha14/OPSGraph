import uuid
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel

from agent.graph import sre_agent
from agent.state.sre_state import Incident

app = FastAPI(
    title="OpsGraph Incident Intake API",
    description="Webhook entrypoint for PagerDuty, Grafana, and Sentry alerts.",
    version="1.0.0"
)

class AlertPayload(BaseModel):
    source: str 
    service: str
    severity: str
    description: str
    labels: dict = {}

def run_investigation_bg(initial_state: dict, config: dict):
    """Background task to run the agent without blocking the webhook response."""
    print(f"\\n[Intake] Starting background investigation... Thread: {config['configurable']['thread_id']}")
    try:
        sre_agent.invoke(initial_state, config=config)
        print("\\n[Intake] Background investigation paused/completed.")
    except Exception as e:
        print(f"\\n[Intake Error] Agent execution failed: {e}")

@app.post("/api/v1/intake")
async def receive_incident(alert: AlertPayload, background_tasks: BackgroundTasks):
    """
    Receives an external alert, normalizes it into an OpsGraph Incident,
    and kicks off the LangGraph SRE Agent workflow asynchronously.
    """
    try:
        normalized_incident = Incident(
            service=alert.service,
            severity=alert.severity,
            symptoms=[alert.description] + [f"{k}: {v}" for k, v in alert.labels.items()]
        )
        
        initial_state = {
            "incident": normalized_incident,
            "messages": [],
        }
        
        run_id = str(uuid.uuid4())
        config = {"configurable": {"thread_id": run_id}}
        
        background_tasks.add_task(run_investigation_bg, initial_state, config)
        
        return {
            "status": "accepted",
            "run_id": run_id,
            "message": "Incident intake successful. Agent dispatched in background."
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
