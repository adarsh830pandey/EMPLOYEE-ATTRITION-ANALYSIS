"""Clean the raw IBM HR Attrition dataset and generate a data quality report."""

from pathlib import Path
import sys
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent
RAW_CSV = PROJECT_ROOT / "data" / "employees.csv"
CLEANED_CSV = PROJECT_ROOT / "data" / "cleaned_employees.csv"
QUALITY_REPORT_PATH = PROJECT_ROOT / "docs" / "data_quality_report.txt"

SELECTED_COLUMNS = [
    "EmployeeNumber",
    "Age",
    "Gender",
    "Department",
    "JobRole",
    "Attrition",
    "MonthlyIncome",
    "YearsAtCompany",
    "OverTime",
    "JobSatisfaction",
    "WorkLifeBalance",
    "Education",
    "TotalWorkingYears",
    "YearsSinceLastPromotion",
]

VALID_ATTRITION_VALUES = {"Yes", "No"}

TENURE_BAND_LABELS = ["0-2 Years", "3-5 Years", "6-10 Years", "10+ Years"]
SALARY_BAND_LABELS = [
    "Low (<3,000)",
    "Medium (3,000-6,000)",
    "High (6,001-10,000)",
    "Very High (>10,000)",
]


def assign_tenure_group(years: float) -> str:
    """Categorize YearsAtCompany into standard tenure buckets."""
    if years <= 2:
        return "0-2 Years"
    if years <= 5:
        return "3-5 Years"
    if years <= 10:
        return "6-10 Years"
    return "10+ Years"


def assign_salary_band(income: float) -> str:
    """Categorize MonthlyIncome into documented salary bands."""
    if income < 3000:
        return "Low (<3,000)"
    if income <= 6000:
        return "Medium (3,000-6,000)"
    if income <= 10000:
        return "High (6,001-10,000)"
    return "Very High (>10,000)"


def detect_salary_outliers_iqr(series: pd.Series) -> tuple[pd.Series, dict]:
    """Flag salary outliers using the 1.5 * IQR rule without removing records."""
    q1 = float(series.quantile(0.25))
    q3 = float(series.quantile(0.75))
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr
    is_outlier = ((series < lower_bound) | (series > upper_bound)).astype(int)
    stats = {
        "q1": q1,
        "q3": q3,
        "iqr": iqr,
        "lower_bound": lower_bound,
        "upper_bound": upper_bound,
        "outlier_count": int(is_outlier.sum()),
    }
    return is_outlier, stats


def validate_employee_ids(df: pd.DataFrame) -> int:
    """Validate that EmployeeNumber has no missing or duplicate IDs."""
    if df["EmployeeNumber"].isna().any():
        raise ValueError("EmployeeNumber contains missing values.")
    dup_count = int(df["EmployeeNumber"].duplicated().sum())
    if dup_count > 0:
        raise ValueError(f"Found {dup_count} duplicate EmployeeNumber value(s).")
    return dup_count


def validate_attrition_values(df: pd.DataFrame) -> None:
    """Validate that Attrition only contains 'Yes' or 'No'."""
    observed = set(df["Attrition"].dropna().astype(str).str.strip().unique())
    invalid = observed - VALID_ATTRITION_VALUES
    if df["Attrition"].isna().any() or invalid:
        raise ValueError(
            f"Invalid Attrition value(s) detected: {sorted(invalid)}. "
            f"Allowed values: {sorted(VALID_ATTRITION_VALUES)}."
        )


def handle_missing_tenure(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """
    Impute missing or negative YearsAtCompany values using an explicit median policy:
    1. Flag affected records in TenureMissingFlag (1 = imputed, 0 = original).
    2. Impute using overall dataset median of valid (>= 0) YearsAtCompany values
       (falls back to 0.0 if no valid tenure values exist).
    """
    result = df.copy()
    result["YearsAtCompany"] = pd.to_numeric(result["YearsAtCompany"], errors="coerce")
    invalid_mask = result["YearsAtCompany"].isna() | (result["YearsAtCompany"] < 0)
    missing_count = int(invalid_mask.sum())

    valid_tenures = result.loc[~invalid_mask, "YearsAtCompany"]
    fill_value = float(valid_tenures.median()) if len(valid_tenures) > 0 else 0.0

    result["TenureMissingFlag"] = invalid_mask.astype(int)
    if missing_count > 0:
        result.loc[invalid_mask, "YearsAtCompany"] = fill_value

    info = {
        "missing_or_negative_tenure_count": missing_count,
        "imputed_value": fill_value,
        "policy": (
            "Flagged missing/negative YearsAtCompany in TenureMissingFlag and imputed "
            "with the median of valid YearsAtCompany values."
        ),
    }
    return result, info


def clean_employee_data(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Run full cleaning, validation, feature engineering, and quality metrics."""
    missing_cols = [col for col in SELECTED_COLUMNS if col not in raw_df.columns]
    if missing_cols:
        raise ValueError(f"Input dataset is missing required columns: {missing_cols}")

    df = raw_df[SELECTED_COLUMNS].copy()
    initial_rows = len(df)
    exact_duplicates = int(df.duplicated().sum())
    missing_before = {col: int(df[col].isna().sum()) for col in df.columns}

    # Standardize string columns before validation
    text_columns = ["Gender", "Department", "JobRole", "Attrition", "OverTime"]
    for col in text_columns:
        df[col] = df[col].astype("string").str.strip()

    # Validate uniqueness and allowed attrition values
    duplicate_emp_ids = validate_employee_ids(df)
    validate_attrition_values(df)

    # Standardize numeric columns
    int_columns = [
        "EmployeeNumber",
        "Age",
        "JobSatisfaction",
        "WorkLifeBalance",
        "Education",
        "TotalWorkingYears",
        "YearsSinceLastPromotion",
    ]
    for col in int_columns:
        df[col] = pd.to_numeric(df[col], errors="raise").astype(int)

    df["MonthlyIncome"] = pd.to_numeric(df["MonthlyIncome"], errors="raise").astype(float)

    # Handle missing tenure explicitly
    df, tenure_info = handle_missing_tenure(df)
    df["YearsAtCompany"] = df["YearsAtCompany"].astype(float)

    # Flag salary outliers using IQR (retain all valid high earners)
    df["SalaryOutlierFlag"], iqr_stats = detect_salary_outliers_iqr(df["MonthlyIncome"])

    # Derived analytical columns
    df["AttritionFlag"] = (df["Attrition"] == "Yes").astype(int)
    df["TenureGroup"] = df["YearsAtCompany"].apply(assign_tenure_group)
    df["SalaryBand"] = df["MonthlyIncome"].apply(assign_salary_band)

    # Convert string dtype back to plain object/str for clean CSV export
    for col in text_columns + ["TenureGroup", "SalaryBand"]:
        df[col] = df[col].astype(str)

    missing_after = {col: int(df[col].isna().sum()) for col in df.columns}

    report = {
        "initial_rows": initial_rows,
        "final_rows": len(df),
        "exact_duplicate_rows": exact_duplicates,
        "duplicate_employee_ids": duplicate_emp_ids,
        "missing_before": missing_before,
        "missing_after": missing_after,
        "tenure_handling": tenure_info,
        "salary_iqr": iqr_stats,
        "attrition_yes": int((df["AttritionFlag"] == 1).sum()),
        "attrition_no": int((df["AttritionFlag"] == 0).sum()),
        "attrition_rate_pct": round(float(df["AttritionFlag"].mean() * 100), 2),
        "departments": df["Department"].value_counts().to_dict(),
    }
    return df, report


def format_quality_report(report: dict) -> str:
    """Format the data quality metrics into a readable text report."""
    iqr = report["salary_iqr"]
    tenure = report["tenure_handling"]
    lines = [
        "============================================================",
        "           EMPLOYEE ATTRITION - DATA QUALITY REPORT",
        "============================================================",
        "",
        "1. RECORD SUMMARY",
        f"   - Initial Row Count          : {report['initial_rows']}",
        f"   - Final Cleaned Row Count    : {report['final_rows']}",
        f"   - Exact Duplicate Rows       : {report['exact_duplicate_rows']}",
        f"   - Duplicate Employee IDs     : {report['duplicate_employee_ids']}",
        f"   - Attrition = Yes            : {report['attrition_yes']}",
        f"   - Attrition = No             : {report['attrition_no']}",
        f"   - Overall Attrition Rate (%) : {report['attrition_rate_pct']:.2f}%",
        "",
        "2. MISSING VALUE AUDIT (BEFORE vs AFTER CLEANING)",
    ]
    for col, count_before in report["missing_before"].items():
        count_after = report["missing_after"].get(col, 0)
        lines.append(f"   - {col:<26}: Before={count_before}, After={count_after}")

    lines.extend([
        "",
        "3. MISSING TENURE HANDLING POLICY",
        f"   - Policy               : {tenure['policy']}",
        f"   - Missing/Invalid Found: {tenure['missing_or_negative_tenure_count']}",
        f"   - Imputation Value     : {tenure['imputed_value']:.2f} years",
        "",
        "4. SALARY OUTLIER DETECTION (IQR METHOD - RETAINED, NOT REMOVED)",
        f"   - Q1 (25th Percentile) : {iqr['q1']:.2f}",
        f"   - Q3 (75th Percentile) : {iqr['q3']:.2f}",
        f"   - IQR (Q3 - Q1)        : {iqr['iqr']:.2f}",
        f"   - Lower Fence          : {iqr['lower_bound']:.2f}",
        f"   - Upper Fence          : {iqr['upper_bound']:.2f}",
        f"   - Outliers Flagged     : {iqr['outlier_count']} (kept in dataset with SalaryOutlierFlag=1)",
        "",
        "5. FEATURE BOUNDARIES",
        "   - TenureGroup:",
        "       * 0-2 Years  : YearsAtCompany <= 2",
        "       * 3-5 Years  : 2 < YearsAtCompany <= 5",
        "       * 6-10 Years : 5 < YearsAtCompany <= 10",
        "       * 10+ Years  : YearsAtCompany > 10",
        "   - SalaryBand (MonthlyIncome):",
        "       * Low (<3,000)         : MonthlyIncome < 3000",
        "       * Medium (3,000-6,000) : 3000 <= MonthlyIncome <= 6000",
        "       * High (6,001-10,000)  : 6000 < MonthlyIncome <= 10000",
        "       * Very High (>10,000)  : MonthlyIncome > 10000",
        "",
        "6. DEPARTMENT HEADCOUNT BREAKDOWN",
    ])
    for dept, count in sorted(report["departments"].items()):
        lines.append(f"   - {dept:<26}: {count}")

    lines.append("============================================================")
    return "\n".join(lines) + "\n"


def main() -> int:
    if not RAW_CSV.exists():
        raise FileNotFoundError(f"Raw dataset not found at {RAW_CSV}. Run download_data.py first.")

    raw_df = pd.read_csv(RAW_CSV)
    cleaned_df, report = clean_employee_data(raw_df)

    CLEANED_CSV.parent.mkdir(parents=True, exist_ok=True)
    cleaned_df.to_csv(CLEANED_CSV, index=False)

    QUALITY_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    report_text = format_quality_report(report)
    QUALITY_REPORT_PATH.write_text(report_text, encoding="utf-8")

    print(report_text)
    print(f"Saved cleaned dataset to: {CLEANED_CSV}")
    print(f"Saved quality report to : {QUALITY_REPORT_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

