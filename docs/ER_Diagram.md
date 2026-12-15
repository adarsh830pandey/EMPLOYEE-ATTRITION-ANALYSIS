# Entity-Relationship (ER) Diagram

The Oracle SQL database normalizes departments into a parent `DEPARTMENTS` table referenced by `EMPLOYEES` via a foreign key (`department_id`).

```mermaid
erDiagram
    DEPARTMENTS ||--o{ EMPLOYEES : contains

    DEPARTMENTS {
        NUMBER department_id PK
        VARCHAR2 department_name UK
    }

    EMPLOYEES {
        NUMBER employee_number PK
        NUMBER department_id FK
        NUMBER age
        VARCHAR2 gender
        VARCHAR2 job_role
        VARCHAR2 attrition
        NUMBER attrition_flag
        NUMBER monthly_income
        NUMBER years_at_company
        VARCHAR2 over_time
        NUMBER job_satisfaction
        NUMBER work_life_balance
        NUMBER education
        NUMBER total_working_years
        NUMBER years_since_last_promo
        VARCHAR2 tenure_group
        VARCHAR2 salary_band
        NUMBER salary_outlier_flag
        NUMBER tenure_missing_flag
    }
```

## Schema Notes

- **Primary Keys:** `DEPARTMENTS(department_id)` and `EMPLOYEES(employee_number)`.
- **Foreign Key:** `EMPLOYEES.department_id` references `DEPARTMENTS(department_id)`.
- **Domain Constraints:** `CHECK` constraints enforce valid values for `attrition` (`'Yes'`, `'No'`), `over_time` (`'Yes'`, `'No'`), and binary flags (`0`, `1`).
- **Division-by-Zero Safety:** Analytical queries join from `DEPARTMENTS` with `LEFT JOIN` and use `NULLIF(COUNT(...), 0)` so single-employee or empty departments compute cleanly.

