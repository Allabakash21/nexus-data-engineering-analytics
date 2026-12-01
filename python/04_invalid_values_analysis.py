
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIRS = [
    BASE_DIR / "data" / "raw" / "ecommerce",
    BASE_DIR / "data" / "raw" / "marketing"
]

REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

issues = []

def add_issue(dataset, column, issue, count):
    if count > 0:
        issues.append({
            "dataset": dataset,
            "column": column,
            "issue": issue,
            "invalid_count": int(count)
        })

for folder in RAW_DIRS:
    for file in folder.glob("*.csv"):

        df = pd.read_csv(file)
        name = file.name

        # 1. Negative numeric values
        numeric_checks = {
            "olist_order_items_dataset.csv": [
                "price", "freight_value"
            ],
            "olist_order_payments_dataset.csv": [
                "payment_value", "payment_installments"
            ],
            "olist_products_dataset.csv": [
                "product_weight_g", "product_height_cm",
                "product_width_cm", "product_length_cm"
            ],
            "olist_orders_dataset.csv": [],
        }

        for column in numeric_checks.get(name, []):
            if column in df.columns:
                values = pd.to_numeric(
                    df[column], errors="coerce"
                )
                add_issue(
                    name, column,
                    "Negative numeric values",
                    (values < 0).sum()
                )

        # 2. Geographical coordinate validation
        if name == "olist_geolocation_dataset.csv":

            for column, lower, upper in [
                ("geolocation_lat", -90, 90),
                ("geolocation_lng", -180, 180)
            ]:
                if column in df.columns:
                    values = pd.to_numeric(
                        df[column], errors="coerce"
                    )
                    add_issue(
                        name, column,
                        "Coordinates outside valid range",
                        ((values < lower) | (values > upper)).sum()
                    )

        # 3. Invalid date formats
        date_columns = [
            col for col in df.columns
            if col.endswith("_at") or col.endswith("_date")
        ]

        for column in date_columns:
            original = df[column]
            parsed = pd.to_datetime(
                original, errors="coerce"
            )

            invalid = (
                original.notna() &
                parsed.isna()
            )

            add_issue(
                name, column,
                "Invalid date format",
                invalid.sum()
            )

        # 4. Unexpected order statuses
        if name == "olist_orders_dataset.csv":
            column = "order_status"

            if column in df.columns:
                valid_statuses = {
                    "created", "approved", "invoiced",
                    "processing", "shipped", "delivered",
                    "canceled", "unavailable"
                }

                values = df[column].astype("string").str.strip()

                add_issue(
                    name, column,
                    "Unexpected order status",
                    (~values.isin(valid_statuses) & values.notna()).sum()
                )

# Export report
report = pd.DataFrame(
    issues,
    columns=[
        "dataset", "column",
        "issue", "invalid_count"
    ]
)

output = REPORT_DIR / "05_invalid_values_report.csv"
report.to_csv(output, index=False)

print("=" * 55)
print("NEXUS - INVALID VALUES ANALYSIS")
print("=" * 55)

if report.empty:
    print("No invalid values detected by the configured checks.")
else:
    print(report.to_string(index=False))

print("\nTotal issues identified:", len(report))
print("Report saved at:", output)
