-- ============================================================================
-- Employee Attrition Analysis - Reusable Oracle SQL Summary Views
-- Compatible with Oracle FreeSQL / Oracle LiveSQL / Oracle 19c+
-- ============================================================================

CREATE OR REPLACE VIEW v_overall_attrition_kpi AS
SELECT
    COUNT(*) AS total_employees,
    NVL(SUM(attrition_flag), 0) AS attrition_count,
    COUNT(*) - NVL(SUM(attrition_flag), 0) AS non_attrition_count,
    ROUND(NVL(SUM(attrition_flag) * 100.0 / NULLIF(COUNT(*), 0), 0), 2) AS attrition_rate_pct,
    ROUND(AVG(monthly_income), 2) AS avg_monthly_income,
    ROUND(AVG(years_at_company), 2) AS avg_tenure_years
FROM employees;

CREATE OR REPLACE VIEW v_department_attrition AS
SELECT
    d.department_id,
    d.department_name,
    COUNT(e.employee_number) AS total_employees,
    NVL(SUM(e.attrition_flag), 0) AS attrition_count,
    COUNT(e.employee_number) - NVL(SUM(e.attrition_flag), 0) AS non_attrition_count,
    ROUND(
        NVL(SUM(e.attrition_flag) * 100.0 / NULLIF(COUNT(e.employee_number), 0), 0),
        2
    ) AS attrition_rate_pct,
    ROUND(AVG(e.monthly_income), 2) AS avg_monthly_income
FROM departments d
LEFT JOIN employees e
    ON d.department_id = e.department_id
GROUP BY d.department_id, d.department_name;

CREATE OR REPLACE VIEW v_tenure_attrition AS
SELECT
    tenure_group,
    COUNT(*) AS total_employees,
    NVL(SUM(attrition_flag), 0) AS attrition_count,
    COUNT(*) - NVL(SUM(attrition_flag), 0) AS non_attrition_count,
    ROUND(NVL(SUM(attrition_flag) * 100.0 / NULLIF(COUNT(*), 0), 0), 2) AS attrition_rate_pct
FROM employees
GROUP BY tenure_group;

CREATE OR REPLACE VIEW v_salary_band_attrition AS
SELECT
    salary_band,
    COUNT(*) AS total_employees,
    NVL(SUM(attrition_flag), 0) AS attrition_count,
    COUNT(*) - NVL(SUM(attrition_flag), 0) AS non_attrition_count,
    ROUND(NVL(SUM(attrition_flag) * 100.0 / NULLIF(COUNT(*), 0), 0), 2) AS attrition_rate_pct,
    ROUND(AVG(monthly_income), 2) AS avg_monthly_income
FROM employees
GROUP BY salary_band;

CREATE OR REPLACE VIEW v_gender_attrition AS
SELECT
    gender,
    COUNT(*) AS total_employees,
    NVL(SUM(attrition_flag), 0) AS attrition_count,
    COUNT(*) - NVL(SUM(attrition_flag), 0) AS non_attrition_count,
    ROUND(NVL(SUM(attrition_flag) * 100.0 / NULLIF(COUNT(*), 0), 0), 2) AS attrition_rate_pct
FROM employees
GROUP BY gender;

CREATE OR REPLACE VIEW v_dept_role_attrition AS
SELECT
    d.department_name,
    e.job_role,
    COUNT(e.employee_number) AS total_employees,
    NVL(SUM(e.attrition_flag), 0) AS attrition_count,
    ROUND(
        NVL(SUM(e.attrition_flag) * 100.0 / NULLIF(COUNT(e.employee_number), 0), 0),
        2
    ) AS attrition_rate_pct
FROM departments d
INNER JOIN employees e
    ON d.department_id = e.department_id
GROUP BY d.department_name, e.job_role;

