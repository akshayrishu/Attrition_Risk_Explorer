"""
app/utils/config.py
Application configuration — paths, thresholds, model version.
"""
import os
from pathlib import Path

# Project root: two levels up from this file (app/utils/config.py)
ROOT = Path(__file__).resolve().parent.parent.parent

DATA_DIR       = ROOT / "data"
PROCESSED_DIR  = DATA_DIR / "processed"
PREDICTIONS_DIR = DATA_DIR / "predictions"
MODELS_DIR     = ROOT / "models"
MODELS_V1_DIR  = MODELS_DIR / "v1"

# Paths to key processed files
EMPLOYEE_INTELLIGENCE_PATH = PROCESSED_DIR / "employee_intelligence.csv"
ORG_SKILL_GAPS_PATH        = PROCESSED_DIR / "org_skill_gaps.csv"
EMP_RECOMMENDATIONS_PATH   = PROCESSED_DIR / "employee_recommendations.csv"
ATTRITION_PIPELINE_PATH    = MODELS_V1_DIR / "attrition_pipeline.joblib"
MODEL_METADATA_PATH        = MODELS_V1_DIR / "metadata.json"
FEATURES_PATH              = PROCESSED_DIR / "features_engineered.csv"

# Risk thresholds
RISK_HIGH_THRESHOLD   = 0.60
RISK_MEDIUM_THRESHOLD = 0.30

# Ensure predictions directory exists
PREDICTIONS_DIR.mkdir(parents=True, exist_ok=True)

# Model version (loaded from metadata.json at startup)
MODEL_VERSION = "v1"
