# Power BI Desktop Setup Guide (`EmployeeAttrition.pbix`)

> **Note:** A genuine `.pbix` file uses a binary VertiPaq/Analysis Services model created inside Power BI Desktop. Rather than generating an invalid or placeholder `.pbix` file, follow the exact step-by-step instructions below in Microsoft Power BI Desktop (installed at `C:\Program Files\Microsoft Power BI Desktop\bin\PBIDesktop.exe`) to build and save `dashboard/EmployeeAttrition.pbix`.

---

## 1. Load the Cleaned Dataset

1. Open **Power BI Desktop**.
2. Click **Get data** → **Text/CSV**.
3. Browse to `Employee-Attrition-Analysis/data/cleaned_employees.csv` and click **Open**.
4. In the preview window, verify the table name is `cleaned_employees` and click **Transform Data** (Power Query Editor) to verify column types:
   - `EmployeeNumber`, `Age`, `JobSatisfaction`, `WorkLifeBalance`, `Education`, `TotalWorkingYears`, `YearsSinceLastPromotion`, `AttritionFlag`, `SalaryOutlierFlag`, `TenureMissingFlag`: **Whole Number**
   - `MonthlyIncome`, `YearsAtCompany`: **Decimal Number**
   - `Gender`, `Department`, `JobRole`, `Attrition`, `OverTime`, `TenureGroup`, `SalaryBand`: **Text**
5. Click **Close & Apply**.

---

## 2. Create DAX Measures & Sort Columns

1. In **Report View** or **Data View**, select the `cleaned_employees` table in the **Data** pane.
2. Click **New measure** and paste each measure from [dax_measures.txt](dax_measures.txt):
   - `Total Employees` → Format: **Whole number** (`#,##0`)
   - `Attrition Count` → Format: **Whole number** (`#,##0`)
   - `Non-Attrition Count` → Format: **Whole number** (`#,##0`)
   - `Attrition Rate` → Format: **Percentage** (`0.00%`)
   - `Retention Rate` → Format: **Percentage** (`0.00%`)
   - `Average Monthly Income` → Format: **Decimal / Currency** (`#,##0.00`)
   - `Average Tenure` → Format: **Decimal number** (`0.00`)
3. Click **New column** and create `TenureSortOrder` and `SalaryBandSortOrder` from `dax_measures.txt`.
4. Select `TenureGroup` column → **Column tools** → **Sort by column** → choose `TenureSortOrder`.
5. Select `SalaryBand` column → **Column tools** → **Sort by column** → choose `SalaryBandSortOrder`.

---

## 3. Create Drill-Down Hierarchy (`Department` → `JobRole`)

1. In the **Data** pane under `cleaned_employees`, right-click `Department` → **Create hierarchy**.
2. Rename the hierarchy to `Department Hierarchy`.
3. Right-click `JobRole` → **Add to hierarchy** → `Department Hierarchy`.
4. Confirm the hierarchy levels are:
   1. `Department`
   2. `JobRole`

---

## 4. Corporate Theme & Color Palette (No Purple)

Apply a clean corporate layout:
- **Page Canvas Background**: Light Grey `#F4F6F9` (0% transparency)
- **Visual Card Backgrounds**: White `#FFFFFF`, Border `#E0E4E8` (1 px, corner radius 6 px)
- **Typography**: `Segoe UI`
- **Primary Corporate Colors**:
  - Navy Blue: `#1B365D` (Primary bars, retained employees, headers)
  - Teal: `#0D7377` (Secondary bars / tenure / salary comparisons)
  - Muted Red: `#C0392B` (Attrition highlights / alert metrics)
  - Slate Grey: `#5D6D7E` (Supporting labels)
- **Strict Rule**: Do not use any purple shades.

---

## 5. Dashboard Title & Slicers (Top Banner)

1. Insert a **Text box** at the top of the canvas (`Width: 1240`, `Height: 55`):
   - Text: `EMPLOYEE ATTRITION ANALYSIS DASHBOARD`
   - Font: `Segoe UI`, **20 pt Bold**, color `#1B365D`, background `#FFFFFF`.
2. Add **Slicer 1 — Department**:
   - Visual: **Slicer**
   - Field: `cleaned_employees[Department]`
   - Style: **Dropdown** (or Vertical list), Title: `Department`
3. Add **Slicer 2 — Gender**:
   - Visual: **Slicer**
   - Field: `cleaned_employees[Gender]`
   - Style: **Tile** or **Dropdown**, Title: `Gender`

---

## 6. Six KPI Cards (Second Row)

Create 6 **Card** visuals evenly spaced across the row:

| Card # | Visual Title | Field | Expected Unfiltered Value | Accent Color |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `Total Employees` | `[Total Employees]` | `1,470` | `#1B365D` (Navy) |
| 2 | `Attrition Count` | `[Attrition Count]` | `237` | `#C0392B` (Muted Red) |
| 3 | `Non-Attrition Count` | `[Non-Attrition Count]` | `1,233` | `#0D7377` (Teal) |
| 4 | `Attrition Rate` | `[Attrition Rate]` | `16.12%` | `#C0392B` (Muted Red) |
| 5 | `Average Monthly Income` | `[Average Monthly Income]` | `6,502.93` | `#1B365D` (Navy) |
| 6 | `Average Tenure (Years)` | `[Average Tenure]` | `7.01` | `#0D7377` (Teal) |

---

## 7. Core Analytical Visuals (Middle & Bottom Rows)

### Visual 1: Department-Wise Attrition Rate (with Drill-Down)
- **Visual Type**: **Clustered bar chart**
- **Y-axis**: `Department Hierarchy` (`Department` → `JobRole`)
- **X-axis**: `[Attrition Rate]`
- **Data labels**: On (`0.00%`)
- **Bar color**: `#1B365D` (Navy Blue)
- **Title**: `Attrition Rate by Department (Drill-Down to Job Role)`
- **Drill-Down Usage**: Turn on the **Click to turn on Drill Down** (down-arrow icon) in the visual header, then click any department bar (e.g., `Sales`) to drill into `JobRole` (e.g., `Sales Representative` at `39.76%`).

### Visual 2: Attrition Distribution Donut Chart
- **Visual Type**: **Donut chart**
- **Legend**: `cleaned_employees[Attrition]`
- **Values**: `[Total Employees]`
- **Colors**: `No` → `#1B365D` (Navy), `Yes` → `#C0392B` (Muted Red)
- **Detail labels**: Category, data value, percent of total
- **Title**: `Overall Attrition Distribution`

### Visual 3: Tenure-Wise Attrition Rate Column Chart
- **Visual Type**: **Clustered column chart**
- **X-axis**: `cleaned_employees[TenureGroup]` (sorted via `TenureSortOrder`)
- **Y-axis**: `[Attrition Rate]`
- **Bar color**: `#0D7377` (Teal)
- **Data labels**: On (`0.00%`)
- **Title**: `Attrition Rate by Tenure Group`

### Visual 4: Salary-Band-Wise Attrition Rate Chart
- **Visual Type**: **Clustered column chart**
- **X-axis**: `cleaned_employees[SalaryBand]` (sorted via `SalaryBandSortOrder`)
- **Y-axis**: `[Attrition Rate]`
- **Bar color**: `#1B365D` (Navy Blue)
- **Data labels**: On (`0.00%`)
- **Title**: `Attrition Rate by Monthly Salary Band`

### Visual 5: Employee Details Table
- **Visual Type**: **Table**
- **Columns**:
  1. `cleaned_employees[EmployeeNumber]`
  2. `cleaned_employees[Department]`
  3. `cleaned_employees[JobRole]`
  4. `cleaned_employees[Gender]`
  5. `cleaned_employees[TenureGroup]`
  6. `cleaned_employees[SalaryBand]`
  7. `cleaned_employees[MonthlyIncome]`
  8. `cleaned_employees[YearsAtCompany]`
  9. `cleaned_employees[OverTime]`
  10. `cleaned_employees[Attrition]`
- **Conditional Formatting**: Set background/font highlight on `Attrition` (`Yes` → light red tint `#FADBD8`, text `#C0392B`).
- **Title**: `Employee Attrition Details`

---

## 8. Save & Verify Dashboard Interactions

1. Test slicers:
   - Select **Department = Sales** → verify `Total Employees = 446`, `Attrition Count = 92`, `Attrition Rate = 20.63%`.
   - Select **Gender = Female** → verify `Total Employees = 588`, `Attrition Count = 87`, `Attrition Rate = 14.80%`.
   - Clear slicers and click **Drill Down** on `Department Hierarchy` to verify `Department` → `JobRole` breakdown.
2. Save the workbook via **File** → **Save as** → `Employee-Attrition-Analysis/dashboard/EmployeeAttrition.pbix`.
