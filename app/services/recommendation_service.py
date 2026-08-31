"""
app/services/recommendation_service.py
Course recommendation service backed by employee_recommendations.csv.
"""
import pandas as pd
from app.utils.config import EMP_RECOMMENDATIONS_PATH, EMPLOYEE_INTELLIGENCE_PATH
from app.utils.logger import logger


def get_all_recommendations() -> list[dict]:
    """Return all per-employee recommendations."""
    if not EMP_RECOMMENDATIONS_PATH.exists():
        return []
    df = pd.read_csv(EMP_RECOMMENDATIONS_PATH)
    return df.to_dict(orient="records")


def get_employee_recommendation(employee_id: int) -> dict:
    """Return the primary recommendation for one employee."""
    if not EMP_RECOMMENDATIONS_PATH.exists():
        return {}
    df = pd.read_csv(EMP_RECOMMENDATIONS_PATH)
    row = df[df["employee_id"] == employee_id]
    if row.empty:
        return {}
    r = row.iloc[0]
    return {
        "employee_id":          int(employee_id),
        "top_gap_skill":        r.get("top_gap_skill", ""),
        "primary_recommendation": r.get("primary_recommendation", ""),
    }
