"""Download and verify the IBM HR Analytics Employee Attrition dataset."""

from pathlib import Path
import sys
import pandas as pd
import requests

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_CSV = DATA_DIR / "employees.csv"

# Verified public mirrors hosting the original IBM WA_Fn-UseC_-HR-Employee-Attrition.csv
DATASET_URLS = [
    "https://raw.githubusercontent.com/AIOmarRehan/hr-analytics-dashboard/main/WA_Fn-UseC_-HR-Employee-Attrition.csv",
    "https://raw.githubusercontent.com/lprazeres/hr_analytics_employee_attrition_performance/main/WA_Fn-UseC_-HR-Employee-Attrition.csv",
]

REQUIRED_COLUMNS = [
    "EmployeeNumber",
    "Age",
    "Gender",
    "Department",
    "JobRole",
    "Attrition",
    "MonthlyIncome",
    "YearsAtCompany",
    "OverTime",
    "JobSatisfaction",
    "WorkLifeBalance",
    "Education",
    "TotalWorkingYears",
    "YearsSinceLastPromotion",
]


def download_dataset(urls: list[str], destination: Path) -> str:
    """Download the dataset from the first reachable URL and return that URL."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    last_error = None

    for url in urls:
        try:
            print(f"Attempting download from: {url}")
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            if len(response.content) < 10000:
                raise ValueError("Downloaded content is unexpectedly small.")
            destination.write_bytes(response.content)
            print(f"Successfully downloaded to: {destination}")
            return url
        except Exception as exc:
            print(f"Failed from {url}: {exc}")
            last_error = exc

    raise RuntimeError(f"Could not download dataset from any configured URL. Last error: {last_error}")


def verify_raw_dataset(csv_path: Path) -> None:
    """Verify structure and dynamically compute basic dataset statistics."""
    df = pd.read_csv(csv_path)

    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Dataset is missing required columns: {missing_cols}")

    total_records = len(df)
    attrition_counts = df["Attrition"].value_counts(dropna=False).to_dict()
    yes_count = int((df["Attrition"] == "Yes").sum())
    no_count = int((df["Attrition"] == "No").sum())
    attrition_rate = (yes_count / total_records) * 100 if total_records > 0 else 0.0

    print("\n--- Raw Dataset Verification Summary ---")
    print(f"File path          : {csv_path}")
    print(f"Total rows         : {total_records}")
    print(f"Total columns      : {df.shape[1]}")
    print(f"Attrition counts   : {attrition_counts}")
    print(f"Attrition Yes      : {yes_count}")
    print(f"Attrition No       : {no_count}")
    print(f"Attrition Rate (%) : {attrition_rate:.2f}%")
    print(f"Departments        : {sorted(df['Department'].dropna().unique().tolist())}")


def main() -> int:
    source_url = download_dataset(DATASET_URLS, OUTPUT_CSV)
    print(f"Verified source URL: {source_url}")
    verify_raw_dataset(OUTPUT_CSV)
    return 0


if __name__ == "__main__":
    sys.exit(main())

