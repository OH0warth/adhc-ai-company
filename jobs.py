from pydantic import BaseModel, Field
from typing import Optional, Any

class OpportunityCreate(BaseModel):
    title: str
    problem: str
    audience: str
    monetization: str
    score: float = 0.0
    metadata: dict[str, Any] = Field(default_factory=dict)

class OpportunityOut(BaseModel):
    id: int
    title: str
    problem: str
    audience: str
    monetization: str
    score: float
    status: str
    metadata: dict[str, Any]
    class Config:
        from_attributes = True

class ProjectCreate(BaseModel):
    opportunity_id: int
    name: str
    budget_monthly_usd: float = 0.0
    notes: str = ""

class ProjectOut(BaseModel):
    id: int
    opportunity_id: int
    name: str
    stage: str
    budget_monthly_usd: float
    notes: str
    class Config:
        from_attributes = True

class TaskCreate(BaseModel):
    project_id: Optional[int] = None
    type: str
    title: str
    description: str = ""
    payload: dict[str, Any] = Field(default_factory=dict)

class TaskOut(BaseModel):
    id: int
    project_id: Optional[int]
    type: str
    title: str
    description: str
    status: str
    payload: dict[str, Any]
    result: dict[str, Any]
    class Config:
        from_attributes = True

class CycleRequest(BaseModel):
    mode: str = "weekly"  # daily|weekly|manual
    max_new_opportunities: int = 5
