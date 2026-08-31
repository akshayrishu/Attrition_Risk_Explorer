"""
app/api/dashboard.py
GET endpoints for dashboard summary and charts.
"""
import pandas as pd
from fastapi import APIRouter, HTTPException, Query
from typing import Optional

from app.services.attrition_service import get_high_risk_count, get_attrition_by_department
from app.services.engagement_service import get_avg_engagement, get_engagement_by_department
from app.utils.config import EMPLOYEE_INTELLIGENCE_PATH
from app.utils.logger import logger

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary", summary="KPI summary for top-level dashboard cards")
async def dashboard_summary():
    """
    Returns:
    - total_employees
    - high_risk_count
    - avg_engagement_pct
    """
    try:
        if not EMPLOYEE_INTELLIGENCE_PATH.exists():
            raise HTTPException(status_code=503,
                                detail="Employee intelligence data not yet generated. Run notebooks 01-16 first.")
        df          = pd.read_csv(EMPLOYEE_INTELLIGENCE_PATH)
        total       = len(df)
        high_risk   = int((df["Risk"] == "High").sum())
        avg_eng     = round(float(df["Engagement"].mean()), 2)
        return {
            "total_employees": total,
            "high_risk_count": high_risk,
            "avg_engagement_pct": avg_eng,
        }
    except HTTPException:
        raise
    except Exception as exc:
        logger.error(f"dashboard/summary error: {exc}")
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/attrition-by-department",
            summary="Chart-ready attrition risk breakdown by department")
async def attrition_by_department():
    """Returns per-department risk counts and average attrition probability."""
    try:
        data = get_attrition_by_department()
        return {"data": data}
    except Exception as exc:
        logger.error(f"dashboard/attrition-by-department error: {exc}")
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/engagement",
            summary="Engagement breakdown by department")
async def engagement_breakdown():
    """Returns mean/median engagement per department."""
    try:
        data = get_engagement_by_department()
        return {"data": data}
    except Exception as exc:
        logger.error(f"dashboard/engagement error: {exc}")
        raise HTTPException(status_code=500, detail=str(exc))
