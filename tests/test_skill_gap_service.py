"""
tests/test_skill_gap_service.py
Tests for skill gap calculation correctness.
"""
import pytest
import os
import pandas as pd


DATA_EXISTS = os.path.exists("data/processed/employee_skill_gaps.csv")


@pytest.mark.skipif(not DATA_EXISTS, reason="Skill gap data not yet generated — run notebooks 12-13 first")
def test_skill_gap_output_has_expected_columns():
    """Skill gap CSV must have: employee_id, job_role, gap_skill, importance."""
    df = pd.read_csv("data/processed/employee_skill_gaps.csv")
    required_cols = {"employee_id", "job_role", "gap_skill", "importance"}
    assert required_cols.issubset(set(df.columns)), f"Missing columns: {required_cols - set(df.columns)}"


@pytest.mark.skipif(not DATA_EXISTS, reason="Skill gap data not yet generated")
def test_skill_gap_importance_positive():
    """Importance scores must be positive (all are O*NET scores > 0)."""
    df = pd.read_csv("data/processed/employee_skill_gaps.csv")
    assert (df["importance"] > 0).all(), "Some importance scores are <= 0"


@pytest.mark.skipif(not DATA_EXISTS, reason="Skill gap data not yet generated")
def test_top3_gaps_format():
    """Top-3 gaps must be a pipe-separated string of skill names."""
    df = pd.read_csv("data/processed/employee_top3_gaps.csv")
    assert "employee_id"     in df.columns
    assert "top3_skill_gaps" in df.columns
    # Every non-null value should be a string
    non_null = df["top3_skill_gaps"].dropna()
    assert non_null.apply(lambda x: isinstance(x, str)).all()


@pytest.mark.skipif(not DATA_EXISTS, reason="Skill gap data not yet generated")
def test_employee_gap_is_subset_of_required():
    """
    For any employee, their gap skills should NOT appear in their current skills.
    (Verifies the set subtraction logic.)
    """
    gap_df   = pd.read_csv("data/processed/employee_skill_gaps.csv")
    emp_skills = pd.read_csv("data/processed/employee_skills.csv")

    # Check a sample of 5 employees
    sample_ids = gap_df["employee_id"].unique()[:5]
    for emp_id in sample_ids:
        current  = set(emp_skills[emp_skills["employee_id"] == emp_id]["current_skill"].tolist())
        gaps     = set(gap_df[gap_df["employee_id"] == emp_id]["gap_skill"].tolist())
        overlap  = current & gaps
        assert len(overlap) == 0, (
            f"Employee {emp_id}: gap skills overlap with current skills: {overlap}"
        )


@pytest.mark.skipif(not os.path.exists("data/processed/org_skill_gaps.csv"),
                    reason="Org skill gaps not yet generated")
def test_org_severity_values():
    """Severity must be one of HIGH | MEDIUM | LOW."""
    df = pd.read_csv("data/processed/org_skill_gaps.csv")
    valid = {"HIGH", "MEDIUM", "LOW"}
    assert set(df["severity"].unique()).issubset(valid), \
        f"Invalid severity values: {set(df['severity'].unique()) - valid}"
