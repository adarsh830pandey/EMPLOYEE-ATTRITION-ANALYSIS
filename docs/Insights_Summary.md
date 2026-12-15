# Exploratory Data Analysis & Insights Summary

All metrics below are calculated dynamically from `data/cleaned_employees.csv` (1,470 employees, 237 attrition cases, **16.12%** overall attrition rate).  
*Note: Findings describe observed statistical associations in the dataset, not proven causal relationships.*

---

## 1. Overall Baseline & Manual Verification

| Metric | Python Output | Manual Calculation |
| :--- | :--- | :--- |
| Total Employees | `1,470` | `1,233 + 237 = 1,470` |
| Attrition Count (`Yes`) | `237` | `237` |
| Non-Attrition Count (`No`) | `1,233` | `1,470 - 237 = 1,233` |
| Overall Attrition Rate | `16.12%` | `(237 / 1,470) × 100 = 16.1224% → 16.12%` |
| Average Monthly Income | `6,502.93` | Verified via Pandas & SQL `AVG` |
| Average Tenure | `7.01 years` | Verified via Pandas & SQL `AVG` |

![Overall Employee Attrition](charts/01_overall_attrition.png)

---

## 2. Key Chart-Supported Findings

### Insight 1: Overtime Employees Show Nearly Triple the Attrition Rate
- **Employees working OverTime (`Yes`):** `127` attrited out of `416` employees (**30.53%**).
- **Employees not working OverTime (`No`):** `110` attrited out of `1,054` employees (**10.44%**).
- **Observation:** The attrition rate among employees working overtime is nearly **3× higher** than among non-overtime employees (`30.53%` vs `10.44%`). Workload balance and overtime allocation are strongly associated with higher turnover risk.

![Attrition Rate by OverTime Status](charts/06_attrition_by_overtime.png)

---

### Insight 2: Early-Tenure Employees (0–2 Years) Have the Highest Turnover
- **0–2 Years:** `102 / 342` (**29.82%**)
- **3–5 Years:** `60 / 434` (**13.82%**) — manual check: `(60 / 434) × 100 = 13.82%`
- **6–10 Years:** `55 / 448` (**12.28%**)
- **10+ Years:** `20 / 246` (**8.13%**)
- **Observation:** Nearly **3 in 10** employees in their first two years left the organization (`29.82%`), accounting for `102` of all `237` departures (`43.04%` of total attrition). Retention improves steadily as tenure increases, dropping to `8.13%` beyond 10 years.

![Attrition Rate by Tenure Group](charts/03_attrition_by_tenure_group.png)

---

### Insight 3: Lower Salary Bands Experience Substantially Higher Attrition
- **Low (`<3,000`):** `113 / 395` (**28.61%**)
- **Medium (`3,000–6,000`):** `66 / 519` (**12.72%**)
- **High (`6,001–10,000`):** `33 / 275` (**12.00%**)
- **Very High (`>10,000`):** `25 / 281` (**8.90%**)
- **Observation:** Employees in the `Low (<3,000)` monthly income band have an attrition rate (`28.61%`) more than **three times** that of the `Very High (>10,000)` band (`8.90%`). Additionally, 114 high-earning records flagged by the IQR rule (`> 16,581.00`) were retained for audit accuracy rather than removed.

![Attrition Rate by Salary Band](charts/04_attrition_by_salary_band.png)

---

### Insight 4: Sales and Specific Job Roles Carry Elevated Attrition
- **Sales:** `92 / 446` (**20.63%**) — manual check: `(92 / 446) × 100 = 20.63%`
- **Human Resources:** `12 / 63` (**19.05%**) — manual check: `(12 / 63) × 100 = 19.05%`
- **Research & Development:** `133 / 961` (**13.84%**) — manual check: `(133 / 961) × 100 = 13.84%`
- **Drill-Down Role Context:** Within departments, `Sales Representative` has the highest role-level attrition (`33 / 83 = 39.76%`), compared to `Research Director` (`2 / 80 = 2.50%`).
- **Gender Breakdown:** Male attrition is `17.01%` (`150 / 882`) and Female attrition is `14.80%` (`87 / 588`), showing a modest `2.21` percentage-point difference.

![Attrition Rate by Department](charts/02_attrition_by_department.png)
![Attrition Rate by Gender](charts/05_attrition_by_gender.png)

