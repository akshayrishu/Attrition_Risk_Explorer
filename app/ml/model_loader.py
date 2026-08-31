"""
app/ml/model_loader.py
Loads the versioned attrition model pipeline at startup.
"""
import json
import joblib
import pandas as pd
from pathlib import Path
from typing import Optional

from app.utils.config import ATTRITION_PIPELINE_PATH, MODEL_METADATA_PATH
from app.utils.logger import logger


class ModelLoader:
    """Singleton model loader — call load() once at startup."""

    _pipeline = None
    _metadata: dict = {}
    _feature_columns: Optional[list] = None

    @classmethod
    def load(cls) -> None:
        logger.info("Loading attrition model pipeline...")
        if not ATTRITION_PIPELINE_PATH.exists():
            raise FileNotFoundError(f"Pipeline not found: {ATTRITION_PIPELINE_PATH}")

        cls._pipeline = joblib.load(ATTRITION_PIPELINE_PATH)
        logger.info(f"Pipeline loaded: {ATTRITION_PIPELINE_PATH}")

        if MODEL_METADATA_PATH.exists():
            with open(MODEL_METADATA_PATH) as fh:
                cls._metadata = json.load(fh)
            logger.info(f"Model version: {cls._metadata.get('version')} | "
                        f"Algorithm: {cls._metadata.get('algorithm')} | "
                        f"ROC-AUC: {cls._metadata.get('roc_auc')}")

    @classmethod
    def get_pipeline(cls):
        if cls._pipeline is None:
            cls.load()
        return cls._pipeline

    @classmethod
    def get_metadata(cls) -> dict:
        return cls._metadata

    @classmethod
    def get_version(cls) -> str:
        return cls._metadata.get("version", "v1")
