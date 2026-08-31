"""
app/ml/predictor.py
Runs the attrition prediction pipeline and returns probability + risk level.
"""
import numpy as np
import pandas as pd
from typing import Optional

from app.ml.model_loader import ModelLoader
from app.utils.config import RISK_HIGH_THRESHOLD, RISK_MEDIUM_THRESHOLD, FEATURES_PATH
from app.utils.logger import logger


def _risk_level(probability: float) -> str:
    if probability >= RISK_HIGH_THRESHOLD:
        return "High"
    if probability >= RISK_MEDIUM_THRESHOLD:
        return "Medium"
    return "Low"


def _build_feature_row(emp_data: dict) -> pd.DataFrame:
    """
    Converts a raw employee dict (as received from the API) into the
    feature matrix that the trained pipeline expects.
    This mirrors the transformations in notebooks/05_feature_engineering.ipynb.
    """
    from sklearn.preprocessing import LabelEncoder

    # Load feature column list from training data
    feat_df = pd.read_csv(FEATURES_PATH)
    feature_cols = [c for c in feat_df.columns if c != "Attrition_Binary"]

    # Build a single-row DataFrame from the employee dict
    row = {k: [v] for k, v in emp_data.items()}
    df  = pd.DataFrame(row)

    # === Replicate cleaning from NB03 ===
    drop_cols = ["EmployeeNumber", "Attrition", "OverTime",
                 "EmployeeCount", "Over18", "StandardHours"]
    df = df.drop(columns=[c for c in drop_cols if c in df.columns])

    overtime_val = emp_data.get("OverTime", "No")
    df["OverTime_Binary"]    = 1 if overtime_val == "Yes" else 0
    df["Attrition_Binary"]   = 0  # placeholder — not used for prediction

    # === Replicate feature engineering from NB05 ===
    df["income_per_year_at_company"] = (
        df["MonthlyIncome"] / df["YearsAtCompany"].replace(0, 1)
    )
    df["promo_gap"] = df["YearsSinceLastPromotion"]
    df["composite_satisfaction"] = df[[
        "JobSatisfaction", "EnvironmentSatisfaction",
        "RelationshipSatisfaction", "WorkLifeBalance"
    ]].mean(axis=1)
    df["experience_ratio"] = np.where(
        df["TotalWorkingYears"] > 0,
        df["YearsAtCompany"] / df["TotalWorkingYears"],
        0.0
    )

    # === Encode categoricals ===
    cat_cols = df.select_dtypes(include="object").columns.tolist()
    le = LabelEncoder()
    for col in cat_cols:
        df[col + "_enc"] = le.fit_transform(df[col].astype(str))
    df = df.drop(columns=cat_cols)

    # Align columns to training feature set
    df = df.drop(columns=["Attrition_Binary"], errors="ignore")
    for col in feature_cols:
        if col not in df.columns:
            df[col] = 0
    df = df[feature_cols]

    return df


def predict_attrition(
    emp_data: dict,
    employee_id: Optional[int] = None
) -> dict:
    """
    Run the attrition model on one employee record.
    Returns dict with: probability, risk_level, model_version, employee_id.
    """
    pipeline = ModelLoader.get_pipeline()
    version  = ModelLoader.get_version()

    logger.info(f"Prediction requested | employee_id={employee_id} | model={version}")

    feature_row = _build_feature_row(emp_data)
    probability = float(pipeline.predict_proba(feature_row)[0, 1])
    risk        = _risk_level(probability)

    logger.info(f"Prediction completed | employee_id={employee_id} | "
                f"prob={probability:.4f} | risk={risk} | model={version}")

    return {
        "employee_id":           employee_id,
        "attrition_probability": round(probability, 4),
        "risk_level":            risk,
        "model_version":         version,
        "top_risk_factors":      [],  # populated by SHAP in production
    }
