import operator
from typing import TypedDict, List, Dict, Any, Optional, Annotated
from pydantic import BaseModel, Field


class SystemRequirements(BaseModel):
    """Structured requirements extracted from user description."""
    application_type: str = Field(description="Type of application (e.g., Food Delivery, E-commerce, Chat App)")
    target_dau: Optional[int] = Field(default=None, description="Estimated Daily Active Users")
    cloud_provider: Optional[str] = Field(default="AWS", description="Preferred Cloud Provider")
    latency_target: Optional[str] = Field(default="<200ms", description="Target SLA/Latency")
    realtime_needed: bool = Field(default=False, description="Whether WebSockets/real-time streaming is required")
    auth_method: Optional[str] = Field(default="JWT", description="Authentication scheme")
    budget_constraint: Optional[str] = Field(default=None, description="Budget limitations if any")
    additional_notes: Optional[str] = Field(default=None, description="Extra context or constraints")


class AgentState(TypedDict):
    """Unified state dictionary passed across all nodes in the LangGraph workflow."""
    raw_user_input: str
    requirements: Optional[Dict[str, Any]]
    clarification_needed: bool
    clarification_questions: List[str]
    clarification_count: Optional[int]
    plan_tasks: List[str]
    domain_designs: Dict[str, Any]
    review_feedback: Annotated[List[str], operator.add]
    revision_count: int
    is_approved: bool
    final_report: str

