"""Exploratory Data Analysis (EDA) for Employee Attrition Analysis."""

from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from clean_data import SALARY_BAND_LABELS, TENURE_BAND_LABELS

PROJECT_ROOT = Path(__file__).resolve().parent
CLEANED_CSV = PROJECT_ROOT / "data" / "cleaned_employees.csv"
CHARTS_DIR = PROJECT_ROOT / "docs" / "charts"

# Corporate color palette (navy, teal, muted red, slate grey; no purple)
NAVY = "#1B365D"
TEAL = "#0D7377"
MUTED_RED = "#C0392B"
SLATE = "#5D6D7E"
BG_LIGHT = "#F8F9FA"


def configure_plot_style() -> None:
    """Apply clean corporate styling across all charts."""
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": BG_LIGHT,
        "axes.edgecolor": "#D5D8DC",
        "axes.titleweight": "bold",
        "axes.titlesize": 13,
        "axes.labelsize": 11,
        "font.size": 10,
    })


def compute_overall_summary(df: pd.DataFrame) -> dict:
    """Compute overall employee count, attrition count, retention count, and rate."""
    total = len(df)
    attrition_count = int(df["AttritionFlag"].sum())
    retained_count = total - attrition_count
    rate_pct = (attrition_count / total * 100.0) if total > 0 else 0.0
    return {
        "total_employees": total,
        "attrition_count": attrition_count,
        "non_attrition_count": retained_count,
        "attrition_rate_pct": round(rate_pct, 2),
        "avg_monthly_income": round(float(df["MonthlyIncome"].mean()), 2) if total > 0 else 0.0,
        "avg_tenure_years": round(float(df["YearsAtCompany"].mean()), 2) if total > 0 else 0.0,
    }


def compute_group_attrition(
    df: pd.DataFrame,
    group_col: str,
    category_order: list[str] | None = None,
) -> pd.DataFrame:
    """
    Compute attrition counts and group-level attrition rates dynamically.
    Denominator is always that specific group's employee headcount.
    """
    grouped = (
        df.groupby(group_col, dropna=False, observed=False)
        .agg(
            TotalEmployees=("AttritionFlag", "count"),
            AttritionCount=("AttritionFlag", "sum"),
        )
        .reset_index()
    )
    grouped["NonAttritionCount"] = grouped["TotalEmployees"] - grouped["AttritionCount"]
    grouped["AttritionRatePct"] = grouped.apply(
        lambda row: round((row["AttritionCount"] / row["TotalEmployees"]) * 100.0, 2)
        if row["TotalEmployees"] > 0
        else 0.0,
        axis=1,
    )

    if category_order:
        grouped[group_col] = pd.Categorical(
            grouped[group_col], categories=category_order, ordered=True
        )
        grouped = grouped.sort_values(group_col).reset_index(drop=True)
    else:
        grouped = grouped.sort_values("AttritionRatePct", ascending=False).reset_index(drop=True)

    return grouped


def _annotate_bars(ax, values: list[float], suffix: str = "%", counts: list[int] | None = None) -> None:
    """Add clear data labels above vertical bars."""
    for idx, bar in enumerate(ax.patches):
        height = bar.get_height()
        label = f"{values[idx]:.2f}{suffix}"
        if counts is not None:
            label = f"{label}\n(n={counts[idx]})"
        ax.annotate(
            label,
            (bar.get_x() + bar.get_width() / 2.0, height),
            ha="center",
            va="bottom",
            fontsize=9,
            color="#1C2833",
            xytext=(0, 4),
            textcoords="offset points",
        )


def plot_overall_attrition(df: pd.DataFrame, overall: dict, out_path: Path) -> None:
    """Chart 1: Overall employee attrition counts and percentage split."""
    fig, ax = plt.subplots(figsize=(7, 5))
    counts_df = pd.DataFrame({
        "Status": ["Retained (No)", "Attrited (Yes)"],
        "Employees": [overall["non_attrition_count"], overall["attrition_count"]],
    })
    sns.barplot(
        data=counts_df,
        x="Status",
        y="Employees",
        hue="Status",
        palette=[NAVY, MUTED_RED],
        legend=False,
        ax=ax,
    )
    total = overall["total_employees"]
    for idx, bar in enumerate(ax.patches):
        val = int(counts_df.loc[idx, "Employees"])
        pct = (val / total * 100.0) if total > 0 else 0.0
        ax.annotate(
            f"{val:,} ({pct:.2f}%)",
            (bar.get_x() + bar.get_width() / 2.0, bar.get_height()),
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
            xytext=(0, 4),
            textcoords="offset points",
        )

    ax.set_title("Overall Employee Attrition Distribution")
    ax.set_xlabel("Attrition Status")
    ax.set_ylabel("Number of Employees")
    ax.set_ylim(0, max(counts_df["Employees"]) * 1.18)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_rate_bar_chart(
    group_df: pd.DataFrame,
    group_col: str,
    title: str,
    xlabel: str,
    out_path: Path,
    horizontal: bool = False,
    color: str = TEAL,
) -> None:
    """Render a clean bar/column chart of group-level attrition rates."""
    fig, ax = plt.subplots(figsize=(8.5, 5))

    if horizontal:
        sns.barplot(
            data=group_df,
            y=group_col,
            x="AttritionRatePct",
            hue=group_col,
            palette=[NAVY, TEAL, MUTED_RED][: len(group_df)] if len(group_df) <= 3 else None,
            color=None if len(group_df) <= 3 else color,
            legend=False,
            ax=ax,
        )
        max_rate = max(group_df["AttritionRatePct"].max(), 1.0)
        ax.set_xlim(0, max_rate * 1.28)
        for idx, bar in enumerate(ax.patches):
            rate = group_df.loc[idx, "AttritionRatePct"]
            att = int(group_df.loc[idx, "AttritionCount"])
            tot = int(group_df.loc[idx, "TotalEmployees"])
            ax.annotate(
                f"{rate:.2f}% ({att}/{tot})",
                (bar.get_width(), bar.get_y() + bar.get_height() / 2.0),
                ha="left",
                va="center",
                fontsize=9.5,
                xytext=(5, 0),
                textcoords="offset points",
            )
        ax.set_xlabel("Attrition Rate (%)")
        ax.set_ylabel(xlabel)
    else:
        palette = [NAVY, TEAL, SLATE, MUTED_RED][: len(group_df)]
        sns.barplot(
            data=group_df,
            x=group_col,
            y="AttritionRatePct",
            hue=group_col,
            palette=palette,
            legend=False,
            ax=ax,
        )
        max_rate = max(group_df["AttritionRatePct"].max(), 1.0)
        ax.set_ylim(0, max_rate * 1.28)
        _annotate_bars(
            ax,
            group_df["AttritionRatePct"].tolist(),
            suffix="%",
            counts=group_df["TotalEmployees"].tolist(),
        )
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Attrition Rate (%)")

    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def run_eda(cleaned_csv: Path = CLEANED_CSV, charts_dir: Path = CHARTS_DIR) -> dict:
    """Compute all EDA summaries and save all six required charts."""
    if not cleaned_csv.exists():
        raise FileNotFoundError(f"Cleaned dataset not found at {cleaned_csv}. Run clean_data.py first.")

    charts_dir.mkdir(parents=True, exist_ok=True)
    configure_plot_style()

    df = pd.read_csv(cleaned_csv)
    overall = compute_overall_summary(df)
    dept_df = compute_group_attrition(df, "Department")
    tenure_df = compute_group_attrition(df, "TenureGroup", TENURE_BAND_LABELS)
    salary_df = compute_group_attrition(df, "SalaryBand", SALARY_BAND_LABELS)
    gender_df = compute_group_attrition(df, "Gender")
    overtime_df = compute_group_attrition(df, "OverTime", ["No", "Yes"])
    role_df = compute_group_attrition(df, "JobRole")

    # Generate the 6 required charts
    plot_overall_attrition(df, overall, charts_dir / "01_overall_attrition.png")
    plot_rate_bar_chart(
        dept_df,
        "Department",
        "Attrition Rate by Department",
        "Department",
        charts_dir / "02_attrition_by_department.png",
        horizontal=True,
    )
    plot_rate_bar_chart(
        tenure_df,
        "TenureGroup",
        "Attrition Rate by Tenure Group",
        "Tenure Group",
        charts_dir / "03_attrition_by_tenure_group.png",
        horizontal=False,
    )
    plot_rate_bar_chart(
        salary_df,
        "SalaryBand",
        "Attrition Rate by Salary Band",
        "Monthly Income Band",
        charts_dir / "04_attrition_by_salary_band.png",
        horizontal=False,
    )
    plot_rate_bar_chart(
        gender_df,
        "Gender",
        "Attrition Rate by Gender",
        "Gender",
        charts_dir / "05_attrition_by_gender.png",
        horizontal=False,
    )
    plot_rate_bar_chart(
        overtime_df,
        "OverTime",
        "Attrition Rate by OverTime Status",
        "Works OverTime",
        charts_dir / "06_attrition_by_overtime.png",
        horizontal=False,
    )

    return {
        "overall": overall,
        "department": dept_df,
        "tenure": tenure_df,
        "salary": salary_df,
        "gender": gender_df,
        "overtime": overtime_df,
        "job_role": role_df,
    }


def main() -> int:
    results = run_eda()
    print("=== OVERALL SUMMARY ===")
    for k, v in results["overall"].items():
        print(f"  {k}: {v}")

    for name in ["department", "tenure", "salary", "gender", "overtime", "job_role"]:
        print(f"\n=== ATTRITION BY {name.upper()} ===")
        print(results[name].to_string(index=False))

    print(f"\nCharts saved to: {CHARTS_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

