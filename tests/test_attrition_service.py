"""
tests/test_attrition_service.py
Tests for attrition prediction correctness.
"""
import pytest
import os


# Skip model-dependent tests if model isn't trained yet
MODEL_EXISTS = os.path.exists("models/v1/attrition_pipeline.joblib")


SAMPLE_EMPLOYEE = {
    "Age": 35,
    "Gender": "Male",
    "MaritalStatus": "Single",
    "Education": 3,
    "EducationField": "Life Sciences",
    "Department": "Research & Development",
    "JobRole": "Research Scientist",
    "JobLevel": 2,
    "BusinessTravel": "Travel_Rarely",
    "DailyRate": 800.0,
    "HourlyRate": 65.0,
    "MonthlyIncome": 5000.0,
    "MonthlyRate": 14000.0,
    "PercentSalaryHike": 12,
    "EnvironmentSatisfaction": 3,
    "JobSatisfaction": 3,
    "RelationshipSatisfaction": 3,
    "JobInvolvement": 3,
    "WorkLifeBalance": 3,
    "PerformanceRating": 3,
    "NumCompaniesWorked": 2,
    "TotalWorkingYears": 10,
    "YearsAtCompany": 5,
    "YearsInCurrentRole": 3,
    "YearsSinceLastPromotion": 1,
    "YearsWithCurrManager": 2,
    "TrainingTimesLastYear": 2,
    "DistanceFromHome": 5,
    "OverTime": "No",
    "StockOptionLevel": 1,
    "OverTime_Binary": 0,
    "Attrition_Binary": 0,
}


@pytest.mark.skipif(not MODEL_EXISTS, reason="Model not yet trained — run notebooks 06-07 first")
def test_prediction_returns_valid_probability():
    """Attrition prediction must return a float in [0, 1]."""
    from app.ml.predictor import predict_attrition
    result = predict_attrition(SAMPLE_EMPLOYEE, employee_id=1)
    prob   = result["attrition_probability"]
    assert isinstance(prob, float), "Probability must be a float"
    assert 0.0 <= prob <= 1.0, f"Probability out of range: {prob}"


@pytest.mark.skipif(not MODEL_EXISTS, reason="Model not yet trained")
def test_risk_level_assignment():
    """Risk level must be Low / Medium / High based on probability thresholds."""
    from app.ml.predictor import predict_attrition
    from app.utils.config import RISK_HIGH_THRESHOLD, RISK_MEDIUM_THRESHOLD

    result = predict_attrition(SAMPLE_EMPLOYEE, employee_id=2)
    prob   = result["attrition_probability"]
    risk   = result["risk_level"]

    if prob >= RISK_HIGH_THRESHOLD:
        assert risk == "High"
    elif prob >= RISK_MEDIUM_THRESHOLD:
        assert risk == "Medium"
    else:
        assert risk == "Low"


@pytest.mark.skipif(not MODEL_EXISTS, reason="Model not yet trained")
def test_high_risk_profile_scores_higher():
    """
    An employee with high-risk indicators should score higher than a stable profile.
    High-risk indicators: low satisfaction, high overtime, long promo gap, low income.
    """
    from app.ml.predictor import predict_attrition

    high_risk = {**SAMPLE_EMPLOYEE,
                 "EnvironmentSatisfaction": 1, "JobSatisfaction": 1,
                 "WorkLifeBalance": 1, "OverTime": "Yes",
                 "YearsSinceLastPromotion": 10, "MonthlyIncome": 2000.0}
    low_risk  = {**SAMPLE_EMPLOYEE,
                 "EnvironmentSatisfaction": 4, "JobSatisfaction": 4,
                 "WorkLifeBalance": 4, "OverTime": "No",
                 "YearsSinceLastPromotion": 0, "MonthlyIncome": 15000.0}

    prob_high = predict_attrition(high_risk, 3)["attrition_probability"]
    prob_low  = predict_attrition(low_risk,  4)["attrition_probability"]
    assert prob_high > prob_low, (
        f"High-risk profile ({prob_high:.3f}) should score higher than "
        f"low-risk profile ({prob_low:.3f})"
    )
