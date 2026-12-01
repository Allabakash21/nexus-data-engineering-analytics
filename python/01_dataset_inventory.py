
from pathlib import Path
import pandas as pd

# Locate project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
REPORT_DIR = PROJECT_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Find CSV files
csv_files = sorted(RAW_DIR.rglob("*.csv"))

if not csv_files:
    raise FileNotFoundError("No CSV files found!")

print("\nNEXUS DATASET INSPECTION")
print("=" * 50)

summary = []
schema = []

for file_path in csv_files:
    print(f"\nInspecting: {file_path.name}")

    try:
        df = pd.read_csv(file_path, low_memory=False)

        print("Rows:", len(df))
        print("Columns:", len(df.columns))
        print("Duplicates:", df.duplicated().sum())
        print("Missing values:", df.isna().sum().sum())

        summary.append({
            "dataset": file_path.name,
            "rows": len(df),
            "columns": len(df.columns),
            "duplicates": df.duplicated().sum(),
            "missing_values": df.isna().sum().sum()
        })

        for column in df.columns:
            schema.append({
                "dataset": file_path.name,
                "column": column,
                "data_type": str(df[column].dtype),
                "missing_values": df[column].isna().sum(),
                "unique_values": df[column].nunique()
            })

    except Exception as error:
        print("Error:", error)

pd.DataFrame(summary).to_csv(
    REPORT_DIR / "01_dataset_summary.csv", index=False
)

pd.DataFrame(schema).to_csv(
    REPORT_DIR / "02_dataset_schema.csv", index=False
)

print("\nINSPECTION COMPLETED!")
print("Files found:", len(csv_files))
print("Reports saved inside reports folder.")
