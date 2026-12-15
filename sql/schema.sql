-- ============================================================================
-- Employee Attrition Analysis - Oracle SQL Schema
-- Compatible with Oracle FreeSQL / Oracle LiveSQL / Oracle 19c+
-- ============================================================================

-- Optional cleanup if re-running in an existing schema:
-- DROP VIEW v_dept_role_attrition;
-- DROP VIEW v_gender_attrition;
-- DROP VIEW v_salary_band_attrition;
-- DROP VIEW v_tenure_attrition;
-- DROP VIEW v_department_attrition;
-- DROP VIEW v_overall_attrition_kpi;
-- DROP TABLE employees CASCADE CONSTRAINTS;
-- DROP TABLE departments CASCADE CONSTRAINTS;

CREATE TABLE departments (
    department_id   NUMBER(10)     NOT NULL,
    department_name VARCHAR2(100)  NOT NULL,
    CONSTRAINT pk_departments PRIMARY KEY (department_id),
    CONSTRAINT uq_departments_name UNIQUE (department_name)
);

CREATE TABLE employees (
    employee_number         NUMBER(10)     NOT NULL,
    department_id           NUMBER(10)     NOT NULL,
    age                     NUMBER(3)      NOT NULL,
    gender                  VARCHAR2(20)   NOT NULL,
    job_role                VARCHAR2(100)  NOT NULL,
    attrition               VARCHAR2(3)    NOT NULL,
    attrition_flag          NUMBER(1)      NOT NULL,
    monthly_income          NUMBER(10, 2)  NOT NULL,
    years_at_company        NUMBER(5, 2)   NOT NULL,
    over_time               VARCHAR2(3)    NOT NULL,
    job_satisfaction        NUMBER(2)      NOT NULL,
    work_life_balance       NUMBER(2)      NOT NULL,
    education               NUMBER(2)      NOT NULL,
    total_working_years     NUMBER(3)      NOT NULL,
    years_since_last_promo  NUMBER(3)      NOT NULL,
    tenure_group            VARCHAR2(20)   NOT NULL,
    salary_band             VARCHAR2(30)   NOT NULL,
    salary_outlier_flag     NUMBER(1)      NOT NULL,
    tenure_missing_flag     NUMBER(1)      NOT NULL,
    CONSTRAINT pk_employees PRIMARY KEY (employee_number),
    CONSTRAINT fk_emp_department FOREIGN KEY (department_id)
        REFERENCES departments (department_id),
    CONSTRAINT chk_emp_attrition CHECK (attrition IN ('Yes', 'No')),
    CONSTRAINT chk_emp_attrition_flag CHECK (attrition_flag IN (0, 1)),
    CONSTRAINT chk_emp_over_time CHECK (over_time IN ('Yes', 'No')),
    CONSTRAINT chk_emp_salary_outlier CHECK (salary_outlier_flag IN (0, 1)),
    CONSTRAINT chk_emp_tenure_missing CHECK (tenure_missing_flag IN (0, 1)),
    CONSTRAINT chk_emp_income_nonneg CHECK (monthly_income >= 0),
    CONSTRAINT chk_emp_tenure_nonneg CHECK (years_at_company >= 0)
);

CREATE INDEX idx_employees_dept_id ON employees (department_id);
CREATE INDEX idx_employees_tenure_grp ON employees (tenure_group);
CREATE INDEX idx_employees_salary_band ON employees (salary_band);

