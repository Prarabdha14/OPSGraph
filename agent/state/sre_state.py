from typing import List, Optional, TypedDict, Annotated
from pydantic import BaseModel
from langgraph.graph.message import add_messages

class Incident(BaseModel):
    service: str
    severity: str
    symptoms: List[str]

class RemediationPlan(BaseModel):
    steps: List[str]
    risk_level: str
    estimated_time: str

class SREState(TypedDict):
    """The 'History' of our SRE Agent"""
    messages: Annotated[list, add_messages] 
    incident: Optional[Incident]
    diagnosis: Optional[str]

    remediation_plan: Optional[RemediationPlan]
    next_step: Optional[str]
