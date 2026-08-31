"""
tests/test_api.py
Integration tests for FastAPI endpoints using httpx.
"""
import pytest
import os
from fastapi.testclient import TestClient


# Skip all API tests if intelligence data hasn't been generated yet
INTEL_EXISTS = os.path.exists("data/processed/employee_intelligence.csv")
MODEL_EXISTS = os.path.exists("models/v1/attrition_pipeline.joblib")


@pytest.fixture(scope="module")
def client():
    """TestClient wraps the FastAPI app."""
    from app.main import app
    with TestClient(app) as c:
        yield c


VALID_EMPLOYEE_PAYLOAD = {
    "Age": 32,
    "Gender": "Female",
    "MaritalStatus": "Married",
    "Education": 4,
    "EducationField": "Medical",
    "Department": "Research & Development",
    "JobRole": "Laboratory Technician",
    "JobLevel": 2,
    "BusinessTravel": "Travel_Rarely",
    "DailyRate": 950.0,
    "HourlyRate": 70.0,
    "MonthlyIncome": 6000.0,
    "MonthlyRate": 16000.0,
    "PercentSalaryHike": 14,
    "EnvironmentSatisfaction": 3,
    "JobSatisfaction": 4,
    "RelationshipSatisfaction": 3,
    "JobInvolvement": 3,
    "WorkLifeBalance": 3,
    "PerformanceRating": 3,
    "NumCompaniesWorked": 1,
    "TotalWorkingYears": 8,
    "YearsAtCompany": 6,
    "YearsInCurrentRole": 4,
    "YearsSinceLastPromotion": 2,
    "YearsWithCurrManager": 3,
    "TrainingTimesLastYear": 3,
    "DistanceFromHome": 7,
    "OverTime": "No",
    "StockOptionLevel": 2,
}


@pytest.mark.skipif(not MODEL_EXISTS, reason="Model not yet trained")
def test_health_endpoint_returns_200(client):
    """Root endpoint should return 200 and status=running."""
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.json()["status"] == "running"


@pytest.mark.skipif(not MODEL_EXISTS, reason="Model not yet trained")
def test_predict_attrition_valid_input_returns_200(client):
    """Valid employee payload must return 200 with probability in [0, 1]."""
    resp = client.post("/predict/attrition", json=VALID_EMPLOYEE_PAYLOAD)
    assert resp.status_code == 200
    data = resp.json()
    assert "attrition_probability" in data
    prob = data["attrition_probability"]
    assert 0.0 <= prob <= 1.0, f"Probability out of range: {prob}"


@pytest.mark.skipif(not MODEL_EXISTS, reason="Model not yet trained")
def test_predict_attrition_invalid_input_returns_422(client):
    """Invalid payload (missing required field) must return 422 Unprocessable."""
    bad = VALID_EMPLOYEE_PAYLOAD.copy()
    del bad["Age"]  # Remove required field
    resp = client.post("/predict/attrition", json=bad)
    assert resp.status_code == 422


@pytest.mark.skipif(not MODEL_EXISTS, reason="Model not yet trained")
def test_predict_attrition_bad_gender_returns_422(client):
    """Invalid Gender value must be rejected with 422."""
    bad = {**VALID_EMPLOYEE_PAYLOAD, "Gender": "Robot"}
    resp = client.post("/predict/attrition", json=bad)
    assert resp.status_code == 422


@pytest.mark.skipif(not INTEL_EXISTS, reason="Intelligence data not generated")
def test_dashboard_summary_returns_200(client):
    """Dashboard summary must return 200 with the three KPI fields."""
    resp = client.get("/dashboard/summary")
    assert resp.status_code == 200
    data = resp.json()
    assert "total_employees"    in data
    assert "high_risk_count"    in data
    assert "avg_engagement_pct" in data
    assert data["total_employees"] > 0


@pytest.mark.skipif(not INTEL_EXISTS, reason="Intelligence data not generated")
def test_attrition_by_department_returns_200(client):
    """Attrition-by-department endpoint returns a list with department keys."""
    resp = client.get("/dashboard/attrition-by-department")
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert isinstance(data, list)
    assert len(data) > 0
    assert "department" in data[0]


@pytest.mark.skipif(not INTEL_EXISTS, reason="Intelligence data not generated")
def test_skill_gaps_endpoint_returns_200(client):
    """Skill gaps endpoint returns a list with severity field."""
    resp = client.get("/dashboard/skill-gaps")
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert isinstance(data, list)
    if data:
        assert "severity" in data[0]


@pytest.mark.skipif(not INTEL_EXISTS, reason="Intelligence data not generated")
def test_employee_record_not_found_returns_404(client):
    """Non-existent employee ID must return 404."""
    resp = client.get("/employees/999999")
    assert resp.status_code == 404


@pytest.mark.skipif(not INTEL_EXISTS, reason="Intelligence data not generated")
def test_employee_record_valid_id_returns_200(client):
    """Valid employee ID must return 200 with the employee data."""
    import pandas as pd
    df     = pd.read_csv("data/processed/employee_intelligence.csv")
    emp_id = int(df["Employee_ID"].iloc[0])
    resp   = client.get(f"/employees/{emp_id}")
    assert resp.status_code == 200
    assert resp.json()["employee_id"] == emp_id
