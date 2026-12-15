"""Generate Oracle-compatible INSERT statements (sql/load.sql) from cleaned_employees.csv."""

from pathlib import Path
import sys
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent
CLEANED_CSV = PROJECT_ROOT / "data" / "cleaned_employees.csv"
LOAD_SQL = PROJECT_ROOT / "sql" / "load.sql"


def oracle_quote(value: str) -> str:
    """
    Format a Python string as a safe Oracle SQL string literal.
    Escapes single quotes and replaces '&' with CHR(38) concatenation so Oracle
    SQL*Plus / FreeSQL never treats '&' inside 'Research & Development' as a prompt.
    """
    escaped = str(value).replace("'", "''")
    if "&" in escaped:
        parts = escaped.split("&")
        joined = " || CHR(38) || ".join(f"'{part}'" for part in parts)
        return joined
    return f"'{escaped}'"


def build_load_sql(df: pd.DataFrame) -> str:
    """Build complete Oracle INSERT statements for departments and employees."""
    departments = sorted(df["Department"].unique().tolist())
    dept_to_id = {name: idx + 1 for idx, name in enumerate(departments)}

    lines = [
        "-- ============================================================================",
        "-- Employee Attrition Analysis - Oracle SQL Data Load Script",
        "-- Auto-generated from data/cleaned_employees.csv by generate_sql.py",
        "-- Compatible with Oracle FreeSQL / Oracle LiveSQL / Oracle 19c+",
        "-- ============================================================================",
        "",
        "-- 1. Insert Departments",
    ]

    for dept_name, dept_id in dept_to_id.items():
        lines.append(
            f"INSERT INTO departments (department_id, department_name) "
            f"VALUES ({dept_id}, {oracle_quote(dept_name)});"
        )

    lines.extend([
        "",
        f"-- 2. Insert Employees ({len(df)} records)",
    ])

    emp_cols = (
        "employee_number, department_id, age, gender, job_role, attrition, "
        "attrition_flag, monthly_income, years_at_company, over_time, "
        "job_satisfaction, work_life_balance, education, total_working_years, "
        "years_since_last_promo, tenure_group, salary_band, "
        "salary_outlier_flag, tenure_missing_flag"
    )

    for _, row in df.iterrows():
        dept_id = dept_to_id[row["Department"]]
        values = [
            str(int(row["EmployeeNumber"])),
            str(dept_id),
            str(int(row["Age"])),
            oracle_quote(row["Gender"]),
            oracle_quote(row["JobRole"]),
            oracle_quote(row["Attrition"]),
            str(int(row["AttritionFlag"])),
            f"{float(row['MonthlyIncome']):.2f}",
            f"{float(row['YearsAtCompany']):.2f}",
            oracle_quote(row["OverTime"]),
            str(int(row["JobSatisfaction"])),
            str(int(row["WorkLifeBalance"])),
            str(int(row["Education"])),
            str(int(row["TotalWorkingYears"])),
            str(int(row["YearsSinceLastPromotion"])),
            oracle_quote(row["TenureGroup"]),
            oracle_quote(row["SalaryBand"]),
            str(int(row["SalaryOutlierFlag"])),
            str(int(row["TenureMissingFlag"])),
        ]
        lines.append(f"INSERT INTO employees ({emp_cols}) VALUES ({', '.join(values)});")

    lines.extend(["", "COMMIT;", ""])
    return "\n".join(lines)


def main() -> int:
    if not CLEANED_CSV.exists():
        raise FileNotFoundError(f"Cleaned dataset not found at {CLEANED_CSV}. Run clean_data.py first.")

    df = pd.read_csv(CLEANED_CSV)
    sql_content = build_load_sql(df)
    LOAD_SQL.parent.mkdir(parents=True, exist_ok=True)
    LOAD_SQL.write_text(sql_content, encoding="utf-8")

    dept_count = df["Department"].nunique()
    print(f"Generated {LOAD_SQL}")
    print(f"Departments inserted: {dept_count}")
    print(f"Employees inserted  : {len(df)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

