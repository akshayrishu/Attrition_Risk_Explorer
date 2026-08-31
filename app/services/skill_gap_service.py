"""
app/services/skill_gap_service.py
Skill gap analytics from org_skill_gaps.csv and employee_intelligence.csv.
"""
import pandas as pd
from app.utils.config import ORG_SKILL_GAPS_PATH, EMPLOYEE_INTELLIGENCE_PATH
from app.utils.logger import logger


def get_org_skill_gaps(severity_filter: str = None) -> list[dict]:
    """
    Return organisation-wide skill gaps, optionally filtered by severity.
    Severity values: HIGH | MEDIUM | LOW
    """
    if not ORG_SKILL_GAPS_PATH.exists():
        return []
    df = pd.read_csv(ORG_SKILL_GAPS_PATH)
    if severity_filter:
        df = df[df["severity"] == severity_filter.upper()]
    return df.sort_values("employees_missing", ascending=False).to_dict(orient="records")


def get_employee_skill_gap(employee_id: int) -> dict:
    """Return skill gap info for one employee from the intelligence table."""
    if not EMPLOYEE_INTELLIGENCE_PATH.exists():
        return {}
    df = pd.read_csv(EMPLOYEE_INTELLIGENCE_PATH)
    row = df[df["Employee_ID"] == employee_id]
    if row.empty:
        return {}
    r = row.iloc[0]
    return {
        "employee_id": employee_id,
        "role":        r.get("Role", ""),
        "skill_gap":   r.get("Skill_Gap", ""),
    }
