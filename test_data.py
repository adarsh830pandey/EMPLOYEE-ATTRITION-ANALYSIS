"""Automated pytest test suite for Employee Attrition Analysis."""

from pathlib import Path
import re
import pandas as pd
import pytest

from clean_data import (
    SELECTED_COLUMNS,
    clean_employee_data,
    validate_attrition_values,
    validate_employee_ids,
)
from eda import compute_group_attrition, compute_overall_summary

PROJECT_ROOT = Path(__file__).resolve().parent
RAW_CSV = PROJECT_ROOT / "data" / "employees.csv"
CLEANED_CSV = PROJECT_ROOT / "data" / "cleaned_employees.csv"
SCHEMA_SQL = PROJECT_ROOT / "sql" / "schema.sql"
LOAD_SQL = PROJECT_ROOT / "sql" / "load.sql"
QUERIES_SQL = PROJECT_ROOT / "sql" / "queries.sql"
VIEWS_SQL = PROJECT_ROOT / "sql" / "views.sql"


def make_fixture_df(overrides: list[dict] | None = None) -> pd.DataFrame:
    """Build a small, isolated DataFrame fixture without touching the real CSV."""
    base_rows = [
        {
            "EmployeeNumber": 101,
            "Age": 28,
            "Gender": "Female",
            "Department": "Sales",
            "JobRole": "Sales Executive",
            "Attrition": "Yes",
            "MonthlyIncome": 3200,
            "YearsAtCompany": 2,
            "OverTime": "Yes",
            "JobSatisfaction": 3,
            "WorkLifeBalance": 3,
            "Education": 3,
            "TotalWorkingYears": 5,
            "YearsSinceLastPromotion": 1,
        },
        {
            "EmployeeNumber": 102,
            "Age": 34,
            "Gender": "Male",
            "Department": "Sales",
            "JobRole": "Sales Representative",
            "Attrition": "No",
            "MonthlyIncome": 4100,
            "YearsAtCompany": 4,
            "OverTime": "No",
            "JobSatisfaction": 4,
            "WorkLifeBalance": 3,
            "Education": 2,
            "TotalWorkingYears": 8,
            "YearsSinceLastPromotion": 2,
        },
        {
            "EmployeeNumber": 103,
            "Age": 40,
            "Gender": "Male",
            "Department": "Research & Development",
            "JobRole": "Research Scientist",
            "Attrition": "No",
            "MonthlyIncome": 4500,
            "YearsAtCompany": 6,
            "OverTime": "No",
            "JobSatisfaction": 3,
            "WorkLifeBalance": 4,
            "Education": 4,
            "TotalWorkingYears": 12,
            "YearsSinceLastPromotion": 3,
        },
        {
            "EmployeeNumber": 104,
            "Age": 30,
            "Gender": "Female",
            "Department": "Research & Development",
            "JobRole": "Laboratory Technician",
            "Attrition": "No",
            "MonthlyIncome": 3800,
            "YearsAtCompany": 3,
            "OverTime": "No",
            "JobSatisfaction": 2,
            "WorkLifeBalance": 3,
            "Education": 3,
            "TotalWorkingYears": 6,
            "YearsSinceLastPromotion": 1,
        },
        {
            "EmployeeNumber": 105,
            "Age": 45,
            "Gender": "Male",
            "Department": "Human Resources",
            "JobRole": "Human Resources",
            "Attrition": "No",
            "MonthlyIncome": 4300,
            "YearsAtCompany": 10,
            "OverTime": "No",
            "JobSatisfaction": 4,
            "WorkLifeBalance": 3,
            "Education": 4,
            "TotalWorkingYears": 18,
            "YearsSinceLastPromotion": 4,
        },
    ]
    if overrides:
        for idx, patch in enumerate(overrides):
            if idx < len(base_rows):
                base_rows[idx].update(patch)
            else:
                new_row = base_rows[0].copy()
                new_row.update(patch)
                base_rows.append(new_row)
    return pd.DataFrame(base_rows)[SELECTED_COLUMNS]


# ---------------------------------------------------------------------------
# Edge-Case Fixture Tests (Isolated from data/employees.csv)
# ---------------------------------------------------------------------------


def test_missing_tenure_values_handled_with_median_policy():
    """Missing or negative YearsAtCompany must be flagged and imputed via median."""
    fixture = make_fixture_df([
        {"YearsAtCompany": None},      # missing
        {"YearsAtCompany": -2},        # invalid negative
        {"YearsAtCompany": 4},
        {"YearsAtCompany": 6},
        {"YearsAtCompany": 8},
    ])
    cleaned, report = clean_employee_data(fixture)

    assert report["tenure_handling"]["missing_or_negative_tenure_count"] == 2
    assert report["tenure_handling"]["imputed_value"] == 6.0  # median of [4, 6, 8]
    assert cleaned["YearsAtCompany"].isna().sum() == 0
    assert cleaned["TenureMissingFlag"].tolist() == [1, 1, 0, 0, 0]
    assert cleaned.loc[0, "YearsAtCompany"] == 6.0
    assert cleaned.loc[0, "TenureGroup"] == "6-10 Years"


def test_salary_outliers_flagged_not_removed():
    """High-income outliers detected via IQR must be flagged, not deleted."""
    fixture = make_fixture_df([
        {"MonthlyIncome": 3000},
        {"MonthlyIncome": 3500},
        {"MonthlyIncome": 4000},
        {"MonthlyIncome": 4200},
        {"MonthlyIncome": 25000},  # extreme outlier
    ])
    cleaned, report = clean_employee_data(fixture)

    assert len(cleaned) == 5  # outlier row retained
    assert report["salary_iqr"]["outlier_count"] == 1
    assert cleaned["SalaryOutlierFlag"].tolist() == [0, 0, 0, 0, 1]
    assert cleaned.loc[4, "SalaryBand"] == "Very High (>10,000)"


def test_single_employee_department_attrition_rates():
    """Single-employee departments must calculate 100% or 0% cleanly without div-by-zero."""
    fixture = make_fixture_df([
        {"EmployeeNumber": 201, "Department": "Legal", "Attrition": "Yes", "YearsAtCompany": None},
        {"EmployeeNumber": 202, "Department": "Finance", "Attrition": "No", "YearsAtCompany": 5},
        {"EmployeeNumber": 203, "Department": "Sales", "Attrition": "Yes", "YearsAtCompany": 1},
        {"EmployeeNumber": 204, "Department": "Sales", "Attrition": "No", "YearsAtCompany": 3},
        {"EmployeeNumber": 205, "Department": "Sales", "Attrition": "No", "YearsAtCompany": 7},
    ])
    cleaned, _ = clean_employee_data(fixture)
    dept_stats = compute_group_attrition(cleaned, "Department").set_index("Department")

    assert dept_stats.loc["Legal", "TotalEmployees"] == 1
    assert dept_stats.loc["Legal", "AttritionCount"] == 1
    assert dept_stats.loc["Legal", "AttritionRatePct"] == 100.0

    assert dept_stats.loc["Finance", "TotalEmployees"] == 1
    assert dept_stats.loc["Finance", "AttritionCount"] == 0
    assert dept_stats.loc["Finance", "AttritionRatePct"] == 0.0

    assert dept_stats.loc["Sales", "TotalEmployees"] == 3
    assert dept_stats.loc["Sales", "AttritionRatePct"] == 33.33


def test_duplicate_employee_ids_rejected():
    """Duplicate EmployeeNumber values must be caught by validation."""
    fixture = make_fixture_df([
        {"EmployeeNumber": 999},
        {"EmployeeNumber": 999},
    ])
    with pytest.raises(ValueError, match="duplicate EmployeeNumber"):
        validate_employee_ids(fixture)
    with pytest.raises(ValueError, match="duplicate EmployeeNumber"):
        clean_employee_data(fixture)


def test_invalid_attrition_values_rejected():
    """Any Attrition value outside {'Yes', 'No'} must raise ValueError."""
    fixture = make_fixture_df([
        {"Attrition": "Maybe"},
    ])
    with pytest.raises(ValueError, match="Invalid Attrition"):
        validate_attrition_values(fixture)
    with pytest.raises(ValueError, match="Invalid Attrition"):
        clean_employee_data(fixture)


# ---------------------------------------------------------------------------
# Real Cleaned IBM Dataset & Rate Verification Tests
# ---------------------------------------------------------------------------


def test_real_dataset_overall_attrition_rate():
    """Verify actual cleaned IBM dataset matches expected overall counts and 16.12% rate."""
    assert RAW_CSV.exists(), "Raw IBM dataset missing."
    assert CLEANED_CSV.exists(), "Cleaned dataset missing."

    raw_df = pd.read_csv(RAW_CSV)
    cleaned_df = pd.read_csv(CLEANED_CSV)

    assert len(raw_df) == 1470
    assert len(cleaned_df) == 1470

    overall = compute_overall_summary(cleaned_df)
    assert overall["total_employees"] == 1470
    assert overall["attrition_count"] == 237
    assert overall["non_attrition_count"] == 1233
    assert overall["attrition_rate_pct"] == 16.12


def test_real_dataset_department_attrition_rates():
    """Verify department-level counts and attrition rates using group headcounts."""
    df = pd.read_csv(CLEANED_CSV)
    dept_df = compute_group_attrition(df, "Department").set_index("Department")

    assert dept_df["TotalEmployees"].sum() == 1470
    assert dept_df["AttritionCount"].sum() == 237

    assert dept_df.loc["Sales", "TotalEmployees"] == 446
    assert dept_df.loc["Sales", "AttritionCount"] == 92
    assert dept_df.loc["Sales", "AttritionRatePct"] == 20.63

    assert dept_df.loc["Human Resources", "TotalEmployees"] == 63
    assert dept_df.loc["Human Resources", "AttritionCount"] == 12
    assert dept_df.loc["Human Resources", "AttritionRatePct"] == 19.05

    assert dept_df.loc["Research & Development", "TotalEmployees"] == 961
    assert dept_df.loc["Research & Development", "AttritionCount"] == 133
    assert dept_df.loc["Research & Development", "AttritionRatePct"] == 13.84


def test_real_dataset_tenure_attrition_rates():
    """Verify tenure-group counts and attrition rates sum cleanly and match expectations."""
    df = pd.read_csv(CLEANED_CSV)
    tenure_df = compute_group_attrition(
        df, "TenureGroup", ["0-2 Years", "3-5 Years", "6-10 Years", "10+ Years"]
    ).set_index("TenureGroup")

    assert tenure_df["TotalEmployees"].sum() == 1470
    assert tenure_df["AttritionCount"].sum() == 237

    assert tenure_df.loc["0-2 Years", "TotalEmployees"] == 342
    assert tenure_df.loc["0-2 Years", "AttritionCount"] == 102
    assert tenure_df.loc["0-2 Years", "AttritionRatePct"] == 29.82

    assert tenure_df.loc["3-5 Years", "TotalEmployees"] == 434
    assert tenure_df.loc["3-5 Years", "AttritionCount"] == 60
    assert tenure_df.loc["3-5 Years", "AttritionRatePct"] == 13.82

    assert tenure_df.loc["6-10 Years", "TotalEmployees"] == 448
    assert tenure_df.loc["6-10 Years", "AttritionCount"] == 55
    assert tenure_df.loc["6-10 Years", "AttritionRatePct"] == 12.28

    assert tenure_df.loc["10+ Years", "TotalEmployees"] == 246
    assert tenure_df.loc["10+ Years", "AttritionCount"] == 20
    assert tenure_df.loc["10+ Years", "AttritionRatePct"] == 8.13


# ---------------------------------------------------------------------------
# CSV and Oracle SQL Consistency Tests
# ---------------------------------------------------------------------------


def test_csv_and_sql_record_consistency():
    """Ensure sql/load.sql matches data/cleaned_employees.csv record-for-record."""
    df = pd.read_csv(CLEANED_CSV)
    sql_text = LOAD_SQL.read_text(encoding="utf-8")

    dept_inserts = re.findall(
        r"INSERT INTO departments \(department_id, department_name\) VALUES \((\d+), (.+?)\);",
        sql_text,
    )
    assert len(dept_inserts) == df["Department"].nunique() == 3

    dept_id_to_name = {}
    for dept_id_str, raw_expr in dept_inserts:
        # Reconstruct CHR(38) concatenation back to '&'
        normalized = raw_expr.replace("' || CHR(38) || '", "&").strip("'")
        dept_id_to_name[int(dept_id_str)] = normalized

    emp_pattern = re.compile(
        r"INSERT INTO employees \([^)]+\) VALUES "
        r"\((\d+), (\d+), (\d+), '([^']+)', '([^']+)', '([^']+)', (\d+), "
        r"([\d.]+), ([\d.]+), '([^']+)', (\d+), (\d+), (\d+), (\d+), (\d+), "
        r"'([^']+)', '([^']+)', (\d+), (\d+)\);"
    )
    emp_matches = emp_pattern.findall(sql_text)
    assert len(emp_matches) == len(df) == 1470

    sql_records = {}
    for m in emp_matches:
        emp_num = int(m[0])
        sql_records[emp_num] = {
            "Department": dept_id_to_name[int(m[1])],
            "Attrition": m[5],
            "AttritionFlag": int(m[6]),
            "MonthlyIncome": float(m[7]),
            "YearsAtCompany": float(m[8]),
            "TenureGroup": m[15],
            "SalaryBand": m[16],
            "SalaryOutlierFlag": int(m[17]),
        }

    assert len(sql_records) == len(df)
    for _, row in df.iterrows():
        emp_num = int(row["EmployeeNumber"])
        assert emp_num in sql_records
        rec = sql_records[emp_num]
        assert rec["Department"] == row["Department"]
        assert rec["Attrition"] == row["Attrition"]
        assert rec["AttritionFlag"] == int(row["AttritionFlag"])
        assert rec["MonthlyIncome"] == pytest.approx(float(row["MonthlyIncome"]), abs=0.01)
        assert rec["YearsAtCompany"] == pytest.approx(float(row["YearsAtCompany"]), abs=0.01)
        assert rec["TenureGroup"] == row["TenureGroup"]
        assert rec["SalaryBand"] == row["SalaryBand"]
        assert rec["SalaryOutlierFlag"] == int(row["SalaryOutlierFlag"])


def test_oracle_sql_syntax_conventions():
    """Verify Oracle-specific syntax and absence of non-Oracle dialects across SQL files."""
    schema_text = SCHEMA_SQL.read_text(encoding="utf-8")
    queries_text = QUERIES_SQL.read_text(encoding="utf-8")
    views_text = VIEWS_SQL.read_text(encoding="utf-8")

    assert "VARCHAR2" in schema_text
    assert "NUMBER(" in schema_text
    assert "FOREIGN KEY" in schema_text
    assert "PRIMARY KEY" in schema_text

    for forbidden in ["AUTO_INCREMENT", "IFNULL(", "SERIAL", "TINYINT", "LIMIT "]:
        assert forbidden not in schema_text
        assert forbidden not in queries_text
        assert forbidden not in views_text

    assert "NULLIF(" in queries_text
    assert "NVL(" in queries_text
    assert "CREATE OR REPLACE VIEW" in views_text

