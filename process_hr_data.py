"""
HR Analytics & Employee Attrition - Data Cleaning Pipeline
Cleans and standardizes raw IBM HR Analytics Employee Attrition dataset.
Preserves existing business logic, handles categorical bins, and produces HR_Data_cleaned.csv.
"""

import argparse
from pathlib import Path
import pandas as pd

REQUIRED_COLUMNS = ("Age", "MonthlyIncome", "Attrition", "Department", "JobRole")
COLUMNS_TO_DROP = [
    "EmployeeCount",
    "Over18",
    "StandardHours",
    "EmployeeNumber",
    "DailyRate",
    "HourlyRate",
    "MonthlyRate",
]


def get_age_bracket(age: float) -> str:
    """Bucket employee age into standard HR demographic brackets."""
    if pd.isna(age):
        return "Unknown"
    if age >= 51:
        return "51-60"
    if age >= 41:
        return "41-50"
    if age >= 31:
        return "31-40"
    if age >= 21:
        return "21-30"
    return "18-20"


def get_salary_band(income: float) -> str:
    """Bucket monthly USD income into Low, Medium, or High salary bands."""
    if pd.isna(income):
        return "Unknown"
    if income <= 5000:
        return "Low"
    if income <= 10000:
        return "Medium"
    return "High"


def transform_hr_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Validate required columns, drop constants, and engineer bracket features."""
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required HR columns: {', '.join(missing)}")
    if df.empty:
        raise ValueError("Input HR dataset is empty")

    cleaned = df.drop(columns=COLUMNS_TO_DROP, errors="ignore").copy()
    cleaned["Age"] = pd.to_numeric(cleaned["Age"], errors="coerce")
    cleaned["MonthlyIncome"] = pd.to_numeric(cleaned["MonthlyIncome"], errors="coerce")
    cleaned = cleaned.dropna(subset=["Age", "MonthlyIncome"]).copy()
    if cleaned.empty:
        raise ValueError("No valid rows remain after numeric validation")

    cleaned["Age Bracket"] = cleaned["Age"].apply(get_age_bracket)
    cleaned["Salary Band"] = cleaned["MonthlyIncome"].apply(get_salary_band)
    return cleaned


def clean_hr_data(source_csv=None, dest_csv=None) -> pd.DataFrame:
    """Load raw HR CSV (or fallback to existing cleaned CSV) and export HR_Data_cleaned.csv."""
    base_dir = Path(__file__).resolve().parent
    source_file = Path(source_csv) if source_csv else base_dir / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
    dest_file = Path(dest_csv) if dest_csv else base_dir / "HR_Data_cleaned.csv"

    print("=" * 60)
    print("HR ANALYTICS DATA CLEANING & TRANSFORMATION PIPELINE")
    print("=" * 60)
    print(f"Working Directory: {base_dir}")

    if not source_file.is_file():
        print(f"\n[INFO] Source file not found: {source_file.name}")
        if dest_file.is_file():
            print(f"[OK] Existing cleaned dataset found: {dest_file.name}")
            df_existing = pd.read_csv(dest_file)
            print(f"     Shape: {df_existing.shape} | Columns: {len(df_existing.columns)}")
            return df_existing
        raise FileNotFoundError(
            f"Raw dataset '{source_file.name}' not found in {base_dir}.\n"
            "Download from: https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset"
        )

    print(f"\nStep 1: Loading raw dataset '{source_file.name}'...")
    df = pd.read_csv(source_file)
    print(f"  Initial records: {df.shape[0]} rows, {df.shape[1]} columns")

    print("\nStep 2: Validating, dropping constants, and engineering brackets...")
    cleaned = transform_hr_dataframe(df)
    print(f"  Retained columns ({len(cleaned.columns)}): {list(cleaned.columns)}")

    print(f"\nSalary Band Distribution:\n{cleaned['Salary Band'].value_counts().to_string()}")
    print(f"\nAge Bracket Distribution:\n{cleaned['Age Bracket'].value_counts().to_string()}")

    print(f"\nStep 3: Exporting cleaned data to '{dest_file.name}'...")
    dest_file.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(dest_file, index=False)
    print(f"[SUCCESS] Cleaned data saved: {dest_file} ({cleaned.shape[0]} rows, {cleaned.shape[1]} cols)")
    return cleaned


def main():
    parser = argparse.ArgumentParser(description="Clean IBM HR Attrition dataset")
    parser.add_argument("--input", dest="source_csv", help="Path to raw HR CSV")
    parser.add_argument("--output", dest="dest_csv", help="Path to output cleaned CSV")
    args = parser.parse_args()
    clean_hr_data(source_csv=args.source_csv, dest_csv=args.dest_csv)


if __name__ == "__main__":
    main()
