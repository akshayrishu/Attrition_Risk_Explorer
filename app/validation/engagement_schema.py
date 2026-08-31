"""
app/validation/engagement_schema.py
Pydantic models for engagement-related validation.
"""
from pydantic import BaseModel, Field
from typing import Optional


class EngagementFilter(BaseModel):
    """Query params for engagement endpoints"""
    department: Optional[str] = None
    min_engagement: Optional[float] = Field(None, ge=0.0, le=100.0)
    max_engagement: Optional[float] = Field(None, ge=0.0, le=100.0)


class EmployeeEngagement(BaseModel):
    """Engagement record for a single employee"""
    employee_id:       int
    department:        str
    job_role:          str
    engagement_score:  float = Field(..., ge=0.0, le=1.0)
    engagement_pct:    float = Field(..., ge=0.0, le=100.0)
    env_satisfaction:  int   = Field(..., ge=1, le=4)
    job_satisfaction:  int   = Field(..., ge=1, le=4)
    rel_satisfaction:  int   = Field(..., ge=1, le=4)
    job_involvement:   int   = Field(..., ge=1, le=4)
    work_life_balance: int   = Field(..., ge=1, le=4)
    performance_rating:int   = Field(..., ge=1, le=4)
