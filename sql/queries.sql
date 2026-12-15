-- ============================================================================
-- Employee Attrition Analysis - Oracle SQL Analytical Queries
-- Compatible with Oracle FreeSQL / Oracle LiveSQL / Oracle 19c+
-- Uses NULLIF(..., 0) to safely handle single-employee or empty groups.
-- ============================================================================

-- 1. Overall Employee Count, Attrition Count, Non-Attrition Count & Rate
SELECT
    COUNT(*) AS total_employees,
    NVL(SUM(attrition_flag), 0) AS attrition_count,
    COUNT(*) - NVL(SUM(attrition_flag), 0) AS non_attrition_count,
    ROUND(NVL(SUM(attrition_flag) * 100.0 / NULLIF(COUNT(*), 0), 0), 2) AS attrition_rate_pct,
    ROUND(AVG(monthly_income), 2) AS avg_monthly_income,
    ROUND(AVG(years_at_company), 2) AS avg_tenure_years
FROM employees;

-- 2. Department-Wise Attrition Analysis (supports single-employee & empty departments)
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
GROUP BY d.department_id, d.department_name
ORDER BY attrition_rate_pct DESC, d.department_name ASC;

-- 3. Tenure-Group Attrition Analysis
SELECT
    tenure_group,
    COUNT(*) AS total_employees,
    NVL(SUM(attrition_flag), 0) AS attrition_count,
    COUNT(*) - NVL(SUM(attrition_flag), 0) AS non_attrition_count,
    ROUND(NVL(SUM(attrition_flag) * 100.0 / NULLIF(COUNT(*), 0), 0), 2) AS attrition_rate_pct,
    ROUND(AVG(years_at_company), 2) AS avg_years_at_company
FROM employees
GROUP BY tenure_group
ORDER BY
    CASE tenure_group
        WHEN '0-2 Years'  THEN 1
        WHEN '3-5 Years'  THEN 2
        WHEN '6-10 Years' THEN 3
        ELSE 4
    END;

-- 4. Salary-Band Attrition Analysis
SELECT
    salary_band,
    COUNT(*) AS total_employees,
    NVL(SUM(attrition_flag), 0) AS attrition_count,
    COUNT(*) - NVL(SUM(attrition_flag), 0) AS non_attrition_count,
    ROUND(NVL(SUM(attrition_flag) * 100.0 / NULLIF(COUNT(*), 0), 0), 2) AS attrition_rate_pct,
    ROUND(AVG(monthly_income), 2) AS avg_monthly_income
FROM employees
GROUP BY salary_band
ORDER BY
    CASE salary_band
        WHEN 'Low (<3,000)'         THEN 1
        WHEN 'Medium (3,000-6,000)' THEN 2
        WHEN 'High (6,001-10,000)'  THEN 3
        ELSE 4
    END;

-- 5. Gender-Wise Attrition Analysis
SELECT
    gender,
    COUNT(*) AS total_employees,
    NVL(SUM(attrition_flag), 0) AS attrition_count,
    COUNT(*) - NVL(SUM(attrition_flag), 0) AS non_attrition_count,
    ROUND(NVL(SUM(attrition_flag) * 100.0 / NULLIF(COUNT(*), 0), 0), 2) AS attrition_rate_pct,
    ROUND(AVG(monthly_income), 2) AS avg_monthly_income
FROM employees
GROUP BY gender
ORDER BY attrition_rate_pct DESC;

-- 6. OverTime Status Attrition Analysis
SELECT
    over_time,
    COUNT(*) AS total_employees,
    NVL(SUM(attrition_flag), 0) AS attrition_count,
    COUNT(*) - NVL(SUM(attrition_flag), 0) AS non_attrition_count,
    ROUND(NVL(SUM(attrition_flag) * 100.0 / NULLIF(COUNT(*), 0), 0), 2) AS attrition_rate_pct
FROM employees
GROUP BY over_time
ORDER BY attrition_rate_pct DESC;

-- 7. Department -> JobRole Drill-Down Attrition Analysis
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
GROUP BY d.department_name, e.job_role
ORDER BY d.department_name ASC, attrition_rate_pct DESC;

-- 8. Flagged Salary Outliers Summary (IQR Method)
SELECT
    salary_outlier_flag,
    COUNT(*) AS employee_count,
    MIN(monthly_income) AS min_income,
    MAX(monthly_income) AS max_income,
    ROUND(NVL(SUM(attrition_flag) * 100.0 / NULLIF(COUNT(*), 0), 0), 2) AS attrition_rate_pct
FROM employees
GROUP BY salary_outlier_flag
ORDER BY salary_outlier_flag DESC;

