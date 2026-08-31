"""
app/api/skills.py
GET endpoints for skill gaps, recommendations, and employee intelligence.
"""
import pandas as pd
from fastapi import APIRouter, HTTPException, Query
from typing import Optional

from app.services.skill_gap_service import get_org_skill_gaps, get_employee_skill_gap
from app.services.recommendation_service import get_all_recommendations, get_employee_recommendation
from app.utils.config import EMPLOYEE_INTELLIGENCE_PATH
from app.utils.logger import logger

router = APIRouter(tags=["Skills & Recommendations"])


@router.get("/dashboard/skill-gaps",
            summary="Organisation-wide skill gap table with severity")
async def org_skill_gaps(severity: Optional[str] = Query(None, description="Filter: HIGH | MEDIUM | LOW")):
    """Returns all org-wide skill gaps, optionally filtered by severity."""
    try:
        data = get_org_skill_gaps(severity_filter=severity)
        return {"data": data, "count": len(data)}
    except Exception as exc:
        logger.error(f"dashboard/skill-gaps error: {exc}")
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/dashboard/recommendations",
            summary="Per-employee training recommendations")
async def all_recommendations():
    """Returns primary training recommendation for every employee."""
    try:
        data = get_all_recommendations()
        return {"data": data, "count": len(data)}
    except Exception as exc:
        logger.error(f"dashboard/recommendations error: {exc}")
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/employees/{employee_id}",
            summary="Full intelligence record for one employee")
async def employee_record(employee_id: int):
    """
    Returns the complete employee intelligence record:
    attrition probability, risk level, engagement score,
    O*NET role mapping, skill gaps, and training recommendation.
    """
    try:
        if not EMPLOYEE_INTELLIGENCE_PATH.exists():
            raise HTTPException(status_code=503,
                                detail="Intelligence data not available. Run notebooks 01-16 first.")
        df  = pd.read_csv(EMPLOYEE_INTELLIGENCE_PATH)
        row = df[df["Employee_ID"] == employee_id]
        if row.empty:
            raise HTTPException(status_code=404,
                                detail=f"Employee {employee_id} not found.")
        record  = row.iloc[0].to_dict()
        # Replace NaN/inf with None so the response is always JSON-serializable
        import math
        record = {k: (None if (isinstance(v, float) and (math.isnan(v) or math.isinf(v))) else v)
                  for k, v in record.items()}
        rec_svc = get_employee_recommendation(employee_id)
        record["primary_recommendation"] = rec_svc.get("primary_recommendation", "")
        return {"employee_id": employee_id, "data": record}
    except HTTPException:
        raise
    except Exception as exc:
        logger.error(f"employees/{employee_id} error: {exc}")
        raise HTTPException(status_code=500, detail=str(exc))
