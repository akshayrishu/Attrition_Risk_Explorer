"""
app/validation/employee_schema.py
Pydantic models for API request validation.
Invalid input returns HTTP 400 before touching any business logic or ML model.

NOTE: These validators mirror the pandas assertions in notebooks/02_data_validation.ipynb.
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from enum import Enum


class TravelFrequency(str, Enum):
    non_travel        = "Non-Travel"
    travel_rarely     = "Travel_Rarely"
    travel_frequently = "Travel_Frequently"


class Department(str, Enum):
    sales        = "Sales"
    rd           = "Research & Development"
    hr           = "Human Resources"


class EmployeeInput(BaseModel):
    """Request body for POST /predict/attrition"""

    # Demographics
    Age:                 int   = Field(..., ge=18, le=100, description="Age (18-100)")
    Gender:              str   = Field(..., description="Male or Female")
    MaritalStatus:       str   = Field(..., description="Single | Married | Divorced")
    Education:           int   = Field(..., ge=1, le=5)
    EducationField:      str

    # Job details
    Department:          str
    JobRole:             str
    JobLevel:            int   = Field(..., ge=1, le=5)
    BusinessTravel:      str

    # Compensation
    DailyRate:           float = Field(..., gt=0)
    HourlyRate:          float = Field(..., gt=0)
    MonthlyIncome:       float = Field(..., gt=0)
    MonthlyRate:         float = Field(..., gt=0)
    PercentSalaryHike:   int   = Field(..., ge=0)

    # Satisfaction (all on 1-4 IBM scale)
    EnvironmentSatisfaction:  int = Field(..., ge=1, le=4)
    JobSatisfaction:          int = Field(..., ge=1, le=4)
    RelationshipSatisfaction: int = Field(..., ge=1, le=4)
    JobInvolvement:           int = Field(..., ge=1, le=4)
    WorkLifeBalance:          int = Field(..., ge=1, le=4)

    # Performance
    PerformanceRating:   int   = Field(..., ge=1, le=4)

    # Work history
    NumCompaniesWorked:  int   = Field(..., ge=0)
    TotalWorkingYears:   int   = Field(..., ge=0)
    YearsAtCompany:      int   = Field(..., ge=0)
    YearsInCurrentRole:  int   = Field(..., ge=0)
    YearsSinceLastPromotion: int = Field(..., ge=0)
    YearsWithCurrManager: int  = Field(..., ge=0)
    TrainingTimesLastYear: int = Field(..., ge=0)

    # Other
    DistanceFromHome:    int   = Field(..., ge=0)
    OverTime:            str   = Field(..., description="Yes or No")
    StockOptionLevel:    int   = Field(..., ge=0, le=3)

    @field_validator("Gender")
    @classmethod
    def validate_gender(cls, v: str) -> str:
        if v not in {"Male", "Female"}:
            raise ValueError("Gender must be 'Male' or 'Female'")
        return v

    @field_validator("OverTime")
    @classmethod
    def validate_overtime(cls, v: str) -> str:
        if v not in {"Yes", "No"}:
            raise ValueError("OverTime must be 'Yes' or 'No'")
        return v

    @field_validator("MaritalStatus")
    @classmethod
    def validate_marital(cls, v: str) -> str:
        if v not in {"Single", "Married", "Divorced"}:
            raise ValueError("MaritalStatus must be Single, Married, or Divorced")
        return v

    model_config = {"extra": "ignore"}


class PredictionResponse(BaseModel):
    """Response body for POST /predict/attrition"""
    employee_id:       Optional[int]
    attrition_probability: float = Field(..., ge=0.0, le=1.0)
    risk_level:        str        # Low | Medium | High
    model_version:     str
    top_risk_factors:  list[str]  = []
