"""
tests/test_validation.py
Tests for API input validation (Pydantic schema).
"""
import pytest
from pydantic import ValidationError
from app.validation.employee_schema import EmployeeInput


BASE_EMPLOYEE = {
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
}


def test_valid_employee_passes():
    """A fully valid employee record should pass validation without errors."""
    emp = EmployeeInput(**BASE_EMPLOYEE)
    assert emp.Age == 35
    assert emp.Gender == "Male"


def test_missing_required_column_raises():
    """Missing a required column should raise ValidationError (-> HTTP 400)."""
    bad = BASE_EMPLOYEE.copy()
    bad.pop("JobSatisfaction")  # Required field
    with pytest.raises(ValidationError):
        EmployeeInput(**bad)


def test_age_out_of_range_raises():
    """Age < 18 or > 100 must be rejected."""
    for bad_age in [-1, 17, 101, 999]:
        bad = {**BASE_EMPLOYEE, "Age": bad_age}
        with pytest.raises(ValidationError, match=r"age|Age|ge|le"):
            EmployeeInput(**bad)


def test_satisfaction_out_of_range_raises():
    """Satisfaction scores must be 1–4."""
    for field in ["EnvironmentSatisfaction", "JobSatisfaction",
                  "RelationshipSatisfaction", "JobInvolvement", "WorkLifeBalance"]:
        for bad_val in [0, 5, -1]:
            bad = {**BASE_EMPLOYEE, field: bad_val}
            with pytest.raises(ValidationError):
                EmployeeInput(**bad)


def test_invalid_gender_raises():
    """Gender must be Male or Female."""
    with pytest.raises(ValidationError):
        EmployeeInput(**{**BASE_EMPLOYEE, "Gender": "Unknown"})


def test_invalid_overtime_raises():
    """OverTime must be Yes or No."""
    with pytest.raises(ValidationError):
        EmployeeInput(**{**BASE_EMPLOYEE, "OverTime": "Maybe"})


def test_invalid_marital_status_raises():
    """MaritalStatus must be Single, Married, or Divorced."""
    with pytest.raises(ValidationError):
        EmployeeInput(**{**BASE_EMPLOYEE, "MaritalStatus": "Widowed"})


def test_distance_from_home_non_negative():
    """DistanceFromHome must be >= 0."""
    with pytest.raises(ValidationError):
        EmployeeInput(**{**BASE_EMPLOYEE, "DistanceFromHome": -1})
