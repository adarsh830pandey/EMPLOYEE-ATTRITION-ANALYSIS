# Dataset Source and Limitations

## 1. Verified Dataset Source

- **Dataset Name:** IBM HR Analytics Employee Attrition & Performance (`WA_Fn-UseC_-HR-Employee-Attrition.csv`)
- **Downloaded File:** `data/employees.csv`
- **Verified Download URL:**  
  `https://raw.githubusercontent.com/AIOmarRehan/hr-analytics-dashboard/main/WA_Fn-UseC_-HR-Employee-Attrition.csv`
- **Fallback Mirror Configured in `download_data.py`:**  
  `https://raw.githubusercontent.com/lprazeres/hr_analytics_employee_attrition_performance/main/WA_Fn-UseC_-HR-Employee-Attrition.csv`

## 2. Verified Dataset Summary

- **Total Rows:** 1,470 employee records
- **Original Columns:** 35
- **Cleaned Core + Derived Columns:** 19 (14 preserved IBM columns + `AttritionFlag`, `TenureGroup`, `SalaryBand`, `SalaryOutlierFlag`, `TenureMissingFlag`)
- **Attrition = Yes:** 237 employees (`16.12%`)
- **Attrition = No:** 1,233 employees (`83.88%`)
- **Departments:**
  - `Research & Development`: 961 employees
  - `Sales`: 446 employees
  - `Human Resources`: 63 employees

## 3. Dataset Limitations

1. **Synthetic Corporate Benchmark:** Originally created by IBM data scientists as a benchmark HR dataset rather than live employee records from a specific company or university.
2. **Cross-Sectional Snapshot:** The dataset does not include hire dates, departure dates, or time-series cohorts, so attrition trends over calendar years or semesters cannot be tracked.
3. **No Exit-Reason Details:** While `Attrition` indicates *whether* an employee left (`Yes`/`No`), it does not distinguish voluntary resignations from retirements or terminations.
4. **Unspecified Salary Currency & Geography:** `MonthlyIncome` values range from `1,009` to `19,999`, without explicit currency or regional cost-of-living metadata.
5. **Constant Raw Columns:** The raw 35-column file includes three constant columns (`EmployeeCount = 1`, `Over18 = 'Y'`, `StandardHours = 80`) that carry zero analytical variance and are excluded from the cleaned table.
6. **Observational Patterns Only:** Relationships observed between overtime, salary band, tenure, and attrition are statistical associations and should not be claimed as proven direct causes without controlled HR studies.

