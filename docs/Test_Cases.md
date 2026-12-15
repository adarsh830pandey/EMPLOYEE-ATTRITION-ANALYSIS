# Test Cases and Validation Report

All automated tests are implemented in [test_data.py](../test_data.py) using `pytest` with isolated synthetic fixtures for edge cases so `data/employees.csv` remains untouched.

## Test Execution Summary

- **Command Run:** `python -m pytest test_data.py -v`
- **Total Tests:** 10
- **Passed:** 10
- **Failed:** 0
- **Execution Time:** 5.60s

---

## Test Case Matrix

| ID | Test Case | Input / Fixture Condition | Expected Behavior | Actual Result |
| :--- | :--- | :--- | :--- | :--- |
| TC-01 | Missing tenure values | Fixture with `None` and `-2` in `YearsAtCompany` (valid values `[4, 6, 8]`) | Flag `TenureMissingFlag = 1`, impute with valid median `6.0`, assign `TenureGroup = 6-10 Years`, zero `NaN` remaining | **PASSED** |
| TC-02 | Salary outliers (IQR) | Fixture with normal incomes (`3000`–`4200`) and one extreme income (`25000`) | Flag `25000` with `SalaryOutlierFlag = 1` without deleting any row (`len == 5`) | **PASSED** |
| TC-03 | Single-employee departments | `Legal` (`n=1`, `Attrition=Yes`, missing tenure) & `Finance` (`n=1`, `Attrition=No`) | Compute `100.0%` for `Legal` and `0.0%` for `Finance` using each group's own count (`1`) without division-by-zero | **PASSED** |
| TC-04 | Duplicate employee IDs | Fixture with repeated `EmployeeNumber = 999` | Validation raises `ValueError` mentioning duplicate `EmployeeNumber` | **PASSED** |
| TC-05 | Invalid attrition values | Fixture with `Attrition = "Maybe"` | Validation raises `ValueError` listing invalid attrition values | **PASSED** |
| TC-06 | Overall attrition rate | `data/cleaned_employees.csv` (1,470 rows) | `Total=1470`, `Yes=237`, `No=1233`, `Rate=16.12%` | **PASSED** |
| TC-07 | Department attrition rates | `data/cleaned_employees.csv` grouped by `Department` | `Sales=20.63% (92/446)`, `HR=19.05% (12/63)`, `R&D=13.84% (133/961)` | **PASSED** |
| TC-08 | Tenure attrition rates | `data/cleaned_employees.csv` grouped by `TenureGroup` | `0-2 Years=29.82%`, `3-5 Years=13.82%`, `6-10 Years=12.28%`, `10+ Years=8.13%` | **PASSED** |
| TC-09 | CSV vs Oracle SQL consistency | Compare `data/cleaned_employees.csv` against `sql/load.sql` | Exact match on all 3 department inserts and all 1,470 employee inserts (IDs, flags, income, tenure, bands) | **PASSED** |
| TC-10 | Oracle SQL syntax check | Inspect `schema.sql`, `queries.sql`, `views.sql` | Uses `VARCHAR2`, `NUMBER`, `NVL`, `NULLIF`, `CREATE OR REPLACE VIEW`; zero MySQL/PostgreSQL-only syntax | **PASSED** |

---

## Independent Manual Verification

- **Overall Rate:** `237 / 1,470 = 0.161224 → 16.12%` (matches Python & SQL).
- **Sales Department:** `92 / 446 = 0.206278 → 20.63%` (matches Python & SQL).
- **0–2 Years Tenure Group:** `102 / 342 = 0.298245 → 29.82%` (matches Python & SQL).
