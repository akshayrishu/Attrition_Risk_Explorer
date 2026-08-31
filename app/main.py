"""
app/main.py
FastAPI application entry point.
All 6 required endpoints are registered here.
"""
import json
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.attrition import router as attrition_router
from app.api.dashboard import router as dashboard_router
from app.api.skills    import router as skills_router
from app.ml.model_loader import ModelLoader
from app.utils.logger import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load model and data at startup; clean up on shutdown."""
    logger.info("Enterprise HR AI — startup sequence")
    try:
        ModelLoader.load()
        meta = ModelLoader.get_metadata()
        logger.info(f"Model ready: {meta.get('algorithm')} v{meta.get('version')} "
                    f"| ROC-AUC={meta.get('roc_auc')}")
    except FileNotFoundError as exc:
        logger.warning(
            f"Model file not found at startup: {exc}. "
            "Run notebooks 06-09 to train and version the model before starting the API."
        )
    yield
    logger.info("Enterprise HR AI — shutdown")


app = FastAPI(
    title="Enterprise HR AI — Workforce Intelligence Platform",
    description=(
        "Answers three questions: Who is at risk of quitting? "
        "Where are the skill gaps? What should each employee learn next?"
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# Allow Streamlit frontend (localhost) to reach the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register all routers ──────────────────────────────────────────────────────
app.include_router(attrition_router)  # POST /predict/attrition
app.include_router(dashboard_router)  # GET  /dashboard/*
app.include_router(skills_router)     # GET  /dashboard/skill-gaps, /dashboard/recommendations, /employees/{id}


@app.get("/", tags=["Health"])
async def root():
    """Health check + API map."""
    meta = ModelLoader.get_metadata()
    return {
        "status": "running",
        "model_version": meta.get("version", "not_loaded"),
        "endpoints": {
            "POST /predict/attrition":          "Predict attrition risk for one employee",
            "GET  /dashboard/summary":          "KPI cards (total employees, high-risk, avg engagement)",
            "GET  /dashboard/attrition-by-department": "Chart-ready risk by department",
            "GET  /dashboard/skill-gaps":       "Org-wide skill gaps with severity",
            "GET  /dashboard/recommendations":  "Per-employee training recommendations",
            "GET  /employees/{employee_id}":    "Full intelligence record for one employee",
        },
    }
