import os
from datetime import datetime
from langchain_mistralai import ChatMistralAI
from agent.state.sre_state import SREState

def generate_postmortem(state: SREState):
    """Generates an automated RCA Postmortem based on the incident history."""
    llm = ChatMistralAI(model="mistral-large-latest")
    
    incident = state.get("incident")
    plan = state.get("remediation_plan")
    messages = state.get("messages", [])
    
    # Extract only the essential conversation context (to avoid massive context length)
    conversation_summary = "\n".join([m.content for m in messages if getattr(m, "type", "") in ["ai", "tool"] and m.content])
    
    system_prompt = f"""
    You are an expert Site Reliability Engineer. Your job is to generate a comprehensive 
    blameless Incident Postmortem Report in Markdown format.
    
    Incident Details:
    - Service: {getattr(incident, 'service', 'Unknown')}
    - Symptoms: {getattr(incident, 'symptoms', 'Unknown')}
    
    Remediation Plan Executed:
    {getattr(plan, 'steps', 'None recorded')}
    
    Investigation Context/Logs:
    {conversation_summary[:3000]} # Truncated to first 3000 chars of evidence
    
    ---
    Please format the report with the following sections exactly:
    # Incident Postmortem: {getattr(incident, 'service', 'UnknownService')}
    
    ## 1. Executive Summary
    ## 2. Timeline
    ## 3. Root Cause Analysis
    ## 4. Remediation Executed
    ## 5. Action Items (Prevention)
    """

    print("\n[POSTMORTEM] Generating Automated RCA Document...")
    response = llm.invoke([("system", system_prompt)])
    
    # Optional: Save the postmortem to disk
    report_content = response.content
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"postmortem_{getattr(incident, 'service', 'unknown')}_{timestamp}.md"
    
    # Create the postmortems directory if it doesn't exist up one level (in OPSGRaph root)
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_dir = os.path.join(base_dir, "postmortems")
    os.makedirs(output_dir, exist_ok=True)
    
    filepath = os.path.join(output_dir, filename)
    with open(filepath, "w") as f:
        f.write(report_content)
        
    print(f"Saved Postmortem to: {filepath}")

    return {
        "messages": [response],
        "next_step": "end"
    }
