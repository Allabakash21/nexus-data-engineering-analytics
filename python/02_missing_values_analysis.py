from pathlib import Path
import pandas as pd

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset folders
RAW_DATA_DIRS = [
    BASE_DIR / "data" / "raw" / "ecommerce",
    BASE_DIR / "data" / "raw" / "marketing"
]

REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

missing_reports = []

for folder in RAW_DATA_DIRS:

    for file in folder.glob("*.csv"):

        df = pd.read_csv(file)
        df = df.replace(r"^\s*$", pd.NA, regex=True)

        for column in df.columns:

            missing_count = df[column].isna().sum()
            total_rows = len(df)

            missing_percentage = (
                missing_count / total_rows * 100
                if total_rows > 0 else 0
            )

            missing_reports.append({
                "dataset": file.name,
                "column": column,
                "total_rows": total_rows,
                "missing_count": missing_count,
                "missing_percentage": round(
                    missing_percentage, 2
                ),
                "data_type": str(df[column].dtype)
            })

report = pd.DataFrame(missing_reports)

if not report.empty:
    report = report.sort_values(
        "missing_count", ascending=False
    )

output_file = REPORT_DIR / "03_missing_values_report.csv"

report.to_csv(output_file, index=False)

print("=" * 55)
print("NEXUS - MISSING VALUES ANALYSIS")
print("=" * 55)

print(report[report["missing_count"] > 0].to_string(index=False))

print("\nTotal columns inspected:", len(report))
print("Columns with missing values:",
      (report["missing_count"] > 0).sum())

print("\nReport saved at:", output_file)