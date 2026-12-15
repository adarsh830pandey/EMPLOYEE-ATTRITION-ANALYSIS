# Problem Statement, Objectives, and KPI Definitions

**Project Number:** 10  
**Project Title:** Employee Attrition Analysis  
**Domain:** HR and Education  
**Academic Level:** B.Tech Second Year, ABES Engineering College  

---

## 1. Problem Statement

Employee attrition—the voluntary or involuntary departure of staff from an organization—creates significant operational disruption, recruitment expenses, and loss of institutional knowledge. Both corporate HR teams and educational institutions need clear visibility into *where* turnover is concentrated across departments, job roles, salary brackets, tenure milestones, and overtime workloads.

Without structured data cleaning, standardized SQL reporting, and interactive dashboards, HR teams struggle to distinguish high-risk employee segments from overall averages. This project builds an end-to-end, reproducible data analytics pipeline using **Python**, **Oracle SQL**, and **Power BI** on the IBM HR Analytics dataset to measure attrition accurately and highlight high-attrition segments.

---

## 2. Project Objectives

1. **Acquire & Audit Data:** Download the genuine IBM HR Analytics Employee Attrition dataset (`1,470` records) and verify record counts and data integrity.
2. **Clean & Standardize:** Build a repeatable Python/Pandas cleaning pipeline handling missing tenure values, duplicate checks, valid attrition checks, IQR salary outlier flagging (without deleting legitimate high earners), and derived bands (`TenureGroup`, `SalaryBand`, `AttritionFlag`).
3. **Perform Exploratory Data Analysis (EDA):** Calculate group-level attrition rates dynamically using each subgroup's own headcount as the denominator, and generate corporate-grade Matplotlib/Seaborn charts.
4. **Model in Oracle SQL:** Design a normalized Oracle FreeSQL relational schema (`departments` and `employees`), auto-generate `load.sql`, and build analytical queries and reusable summary views with division-by-zero protection (`NULLIF`).
5. **Enable Interactive BI Reporting:** Provide DAX measures, a `Department → JobRole` drill-down hierarchy, and exact Power BI Desktop setup instructions for a corporate dashboard with `Department` and `Gender` slicers.
6. **Validate Thoroughly:** Implement automated `pytest` checks covering edge cases (missing tenure, salary outliers, single-employee departments, duplicate IDs, invalid attrition values) and verify CSV-to-SQL consistency.

---

## 3. Key Performance Indicator (KPI) Definitions

| KPI Name | Formula | Business Meaning |
| :--- | :--- | :--- |
| **Total Employees** | `COUNT(EmployeeNumber)` | Total headcount in the selected filter/group context. |
| **Attrition Count** | `SUM(AttritionFlag)` where `Yes = 1, No = 0` | Number of employees who left the organization. |
| **Non-Attrition Count** | `Total Employees - Attrition Count` | Number of retained employees. |
| **Attrition Rate (%)** | `(Attrition Count / Total Employees) × 100` | Percentage of employees who left within a specific group (safe-guarded against zero denominator). |
| **Retention Rate (%)** | `(Non-Attrition Count / Total Employees) × 100` | Percentage of employees retained within a group. |
| **Average Monthly Income** | `AVG(MonthlyIncome)` | Mean monthly salary across employees in the current selection. |
| **Average Tenure (Years)** | `AVG(YearsAtCompany)` | Mean years spent at the organization by employees in the selection. |

