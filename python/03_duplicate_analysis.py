
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DATA_DIRS = [
    BASE_DIR / "data" / "raw" / "ecommerce",
    BASE_DIR / "data" / "raw" / "marketing"
]

REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

duplicate_reports = []

for folder in RAW_DATA_DIRS:

    for file in folder.glob("*.csv"):

        df = pd.read_csv(file)

        total_rows = len(df)

        # Count exact duplicate rows
        duplicate_count = df.duplicated().sum()

        duplicate_percentage = (
            duplicate_count / total_rows * 100
            if total_rows > 0 else 0
        )

        duplicate_reports.append({
            "dataset": file.name,
            "total_rows": total_rows,
            "duplicate_rows": duplicate_count,
            "unique_rows": total_rows - duplicate_count,
            "duplicate_percentage": round(
                duplicate_percentage, 2
            )
        })

report = pd.DataFrame(duplicate_reports)

if not report.empty:
    report = report.sort_values(
        "duplicate_rows",
        ascending=False
    )

output_file = REPORT_DIR / "04_duplicate_analysis.csv"

report.to_csv(output_file, index=False)

print("=" * 55)
print("NEXUS - DUPLICATE RECORDS ANALYSIS")
print("=" * 55)

print(report.to_string(index=False))

print("\nTotal datasets:", len(report))
print("Total duplicate rows:",
      report["duplicate_rows"].sum())

print("\nReport saved at:", output_file)
