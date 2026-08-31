"""
app/services/engagement_service.py
Engagement analytics derived from satisfaction/involvement columns.
No separate engagement file exists — this reads from employee_intelligence.csv.
"""
import pandas as pd
from app.utils.config import EMPLOYEE_INTELLIGENCE_PATH
from app.utils.logger import logger


def get_avg_engagement() -> float:
    """Overall average engagement percentage across all employees."""
    if not EMPLOYEE_INTELLIGENCE_PATH.exists():
        return 0.0
    df = pd.read_csv(EMPLOYEE_INTELLIGENCE_PATH)
    return round(float(df["Engagement"].mean()), 2)


def get_engagement_by_department() -> list[dict]:
    """Engagement breakdown by department."""
    if not EMPLOYEE_INTELLIGENCE_PATH.exists():
        return []
    df = pd.read_csv(EMPLOYEE_INTELLIGENCE_PATH)
    result = (
        df.groupby("Dept")["Engagement"]
        .agg(["mean", "median", "std", "count"])
        .round(2)
        .reset_index()
        .rename(columns={
            "Dept": "department",
            "mean": "avg_engagement",
            "median": "median_engagement",
            "std": "std_engagement",
            "count": "employee_count",
        })
    )
    return result.to_dict(orient="records")


def get_low_engagement_employees(top_n: int = 20) -> list[dict]:
    """Return the N lowest-engagement employees."""
    if not EMPLOYEE_INTELLIGENCE_PATH.exists():
        return []
    df = pd.read_csv(EMPLOYEE_INTELLIGENCE_PATH)
    return (
        df.sort_values("Engagement")
        .head(top_n)[["Employee_ID", "Dept", "Role", "Engagement", "Risk"]]
        .to_dict(orient="records")
    )
