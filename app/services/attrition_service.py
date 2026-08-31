"""
app/services/attrition_service.py
Business logic for attrition prediction, risk aggregation, and department breakdown.
"""
import json
import pandas as pd
from datetime import datetime, UTC
from pathlib import Path

from app.utils.config import (
    EMPLOYEE_INTELLIGENCE_PATH, PREDICTIONS_DIR,
    RISK_HIGH_THRESHOLD, RISK_MEDIUM_THRESHOLD
)
from app.utils.logger import logger
from app.ml.predictor import predict_attrition


def get_high_risk_count() -> int:
    """Return count of High-risk employees from intelligence table."""
    if not EMPLOYEE_INTELLIGENCE_PATH.exists():
        return 0
    df = pd.read_csv(EMPLOYEE_INTELLIGENCE_PATH)
    return int((df["Risk"] == "High").sum())


def get_attrition_by_department() -> list[dict]:
    """Return chart-ready attrition risk by department."""
    if not EMPLOYEE_INTELLIGENCE_PATH.exists():
        return []
    df = pd.read_csv(EMPLOYEE_INTELLIGENCE_PATH)
    result = (
        df.groupby("Dept")
        .agg(
            total_employees=("Employee_ID", "count"),
            high_risk=("Risk", lambda x: (x == "High").sum()),
            medium_risk=("Risk", lambda x: (x == "Medium").sum()),
            low_risk=("Risk", lambda x: (x == "Low").sum()),
            avg_attrition_prob=("Attrition_Prob", "mean"),
        )
        .reset_index()
        .rename(columns={"Dept": "department"})
    )
    result["avg_attrition_prob"] = result["avg_attrition_prob"].round(4)
    return result.to_dict(orient="records")


def predict_and_log(emp_data: dict, employee_id: int = None) -> dict:
    """
    Run prediction and persist result to data/predictions/.
    This is the raw material for drift monitoring.
    """
    result  = predict_attrition(emp_data, employee_id)
    version = result["model_version"]

    # Persist prediction log
    pred_record = {
        "timestamp":             datetime.now(UTC).isoformat(),
        "employee_id":           employee_id,
        "model_version":         version,
        "attrition_probability": result["attrition_probability"],
        "risk_level":            result["risk_level"],
    }

    log_path = PREDICTIONS_DIR / f"predictions_{datetime.now(UTC).strftime('%Y%m%d')}.jsonl"
    with open(log_path, "a") as fh:
        fh.write(json.dumps(pred_record) + "\n")

    logger.info(f"Prediction logged: {log_path.name}")
    return result
