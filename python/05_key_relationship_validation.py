
import pandas as pd
from pathlib import Path

# ==========================================
# NEXUS - PRIMARY & FOREIGN KEY VALIDATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIRS = [
    BASE_DIR / "data" / "raw" / "ecommerce",
    BASE_DIR / "data" / "raw" / "marketing"
]

REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load all datasets
datasets = {}

for folder in RAW_DIRS:
    for file in folder.glob("*.csv"):
        datasets[file.name] = pd.read_csv(
            file, dtype="string"
        )

# ==========================================
# 1. PRIMARY KEY VALIDATION
# ==========================================

primary_keys = {
    "olist_customers_dataset.csv": ["customer_id"],
    "olist_orders_dataset.csv": ["order_id"],
    "olist_order_items_dataset.csv": [
        "order_id", "order_item_id"
    ],
    "olist_order_payments_dataset.csv": [
        "order_id", "payment_sequential"
    ],
    "olist_order_reviews_dataset.csv": ["review_id"],
    "olist_products_dataset.csv": ["product_id"],
    "olist_sellers_dataset.csv": ["seller_id"],
    "product_category_name_translation.csv": [
        "product_category_name"
    ],
    "olist_closed_deals_dataset.csv": ["mql_id"],
    "olist_marketing_qualified_leads_dataset.csv": [
        "mql_id"
    ]
}

results = []

for dataset, keys in primary_keys.items():

    df = datasets[dataset]

    missing_key_rows = df[keys].isna().any(axis=1).sum()

    duplicate_rows = df.duplicated(
        subset=keys
    ).sum()

    results.append({
        "validation_type": "PRIMARY KEY",
        "dataset": dataset,
        "column": ", ".join(keys),
        "reference_dataset": "N/A",
        "total_rows": len(df),
        "missing_key_rows": int(missing_key_rows),
        "duplicate_or_unmatched_rows": int(duplicate_rows),
        "status": (
            "PASS"
            if missing_key_rows == 0 and duplicate_rows == 0
            else "INVESTIGATE"
        )
    })

# ==========================================
# 2. FOREIGN KEY VALIDATION
# ==========================================

foreign_keys = [
    (
        "olist_orders_dataset.csv",
        "customer_id",
        "olist_customers_dataset.csv",
        "customer_id"
    ),
    (
        "olist_order_items_dataset.csv",
        "order_id",
        "olist_orders_dataset.csv",
        "order_id"
    ),
    (
        "olist_order_items_dataset.csv",
        "product_id",
        "olist_products_dataset.csv",
        "product_id"
    ),
    (
        "olist_order_items_dataset.csv",
        "seller_id",
        "olist_sellers_dataset.csv",
        "seller_id"
    ),
    (
        "olist_order_payments_dataset.csv",
        "order_id",
        "olist_orders_dataset.csv",
        "order_id"
    ),
    (
        "olist_order_reviews_dataset.csv",
        "order_id",
        "olist_orders_dataset.csv",
        "order_id"
    ),
    (
        "olist_products_dataset.csv",
        "product_category_name",
        "product_category_name_translation.csv",
        "product_category_name"
    ),
    (
        "olist_closed_deals_dataset.csv",
        "mql_id",
        "olist_marketing_qualified_leads_dataset.csv",
        "mql_id"
    ),
    (
        "olist_closed_deals_dataset.csv",
        "seller_id",
        "olist_sellers_dataset.csv",
        "seller_id"
    )
]

for child_file, child_col, parent_file, parent_col in foreign_keys:

    child_df = datasets[child_file]
    parent_df = datasets[parent_file]

    child_values = child_df[child_col].dropna()
    parent_values = parent_df[parent_col].dropna()

    unmatched_mask = ~child_values.isin(parent_values)

    unmatched_rows = int(unmatched_mask.sum())
    missing_rows = int(child_df[child_col].isna().sum())

    results.append({
        "validation_type": "FOREIGN KEY",
        "dataset": child_file,
        "column": child_col,
        "reference_dataset": parent_file,
        "total_rows": len(child_df),
        "missing_key_rows": missing_rows,
        "duplicate_or_unmatched_rows": unmatched_rows,
        "status": (
            "PASS"
            if unmatched_rows == 0
            else "INVESTIGATE"
        )
    })

# ==========================================
# 3. GEOLOCATION SPECIAL NOTE
# ==========================================

results.append({
    "validation_type": "PRIMARY KEY",
    "dataset": "olist_geolocation_dataset.csv",
    "column": "No predefined unique primary key",
    "reference_dataset": "N/A",
    "total_rows": len(
        datasets["olist_geolocation_dataset.csv"]
    ),
    "missing_key_rows": 0,
    "duplicate_or_unmatched_rows": 0,
    "status": "NOT TESTED - INVESTIGATE NATURAL KEY"
})

# ==========================================
# 4. EXPORT REPORT
# ==========================================

report = pd.DataFrame(results)

output_file = (
    REPORT_DIR / "06_key_relationship_validation.csv"
)

report.to_csv(output_file, index=False)

print("=" * 65)
print("NEXUS - PRIMARY & FOREIGN KEY VALIDATION")
print("=" * 65)

print(report.to_string(index=False))

print("\nPrimary key checks:",
      (report["validation_type"] == "PRIMARY KEY").sum())

print("Foreign key checks:",
      (report["validation_type"] == "FOREIGN KEY").sum())

print("\nIssues requiring investigation:",
      (report["status"] == "INVESTIGATE").sum())

print("\nReport saved at:", output_file)
