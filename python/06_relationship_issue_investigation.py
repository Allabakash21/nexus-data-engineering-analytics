
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

ECOMMERCE = BASE_DIR / "data/raw/ecommerce"
MARKETING = BASE_DIR / "data/raw/marketing"
REPORTS = BASE_DIR / "reports"

# Load datasets
reviews = pd.read_csv(ECOMMERCE / "olist_order_reviews_dataset.csv")
products = pd.read_csv(ECOMMERCE / "olist_products_dataset.csv")
translations = pd.read_csv(ECOMMERCE / "product_category_name_translation.csv")
deals = pd.read_csv(MARKETING / "olist_closed_deals_dataset.csv")
sellers = pd.read_csv(ECOMMERCE / "olist_sellers_dataset.csv")

results = []

# 1. Duplicate review IDs
review_counts = reviews.groupby("review_id").size()
duplicate_reviews = review_counts[review_counts > 1]

for review_id, count in duplicate_reviews.items():
    results.append({
        "issue": "Duplicate review ID",
        "identifier": review_id,
        "related_value": "",
        "record_count": int(count)
    })

# 2. Missing product categories
missing_products = products[
    products["product_category_name"].isna()
]

for product_id in missing_products["product_id"]:
    results.append({
        "issue": "Missing product category",
        "identifier": product_id,
        "related_value": "",
        "record_count": 1
    })

# 3. Product categories without translation
valid_categories = set(
    translations["product_category_name"].dropna()
)

unmatched_products = products[
    products["product_category_name"].notna()
    & ~products["product_category_name"].isin(valid_categories)
]

for _, row in unmatched_products.iterrows():
    results.append({
        "issue": "Unmatched product category",
        "identifier": row["product_id"],
        "related_value": row["product_category_name"],
        "record_count": 1
    })

# 4. Closed deals without matching seller IDs
seller_ids = set(sellers["seller_id"].dropna())

unmatched_deals = deals[
    deals["seller_id"].notna()
    & ~deals["seller_id"].isin(seller_ids)
]

for _, row in unmatched_deals.iterrows():
    results.append({
        "issue": "Unmatched closed deal seller",
        "identifier": row["mql_id"],
        "related_value": row["seller_id"],
        "record_count": 1
    })

# Export detailed investigation
report = pd.DataFrame(
    results,
    columns=[
        "issue",
        "identifier",
        "related_value",
        "record_count"
    ]
)

output = REPORTS / "07_relationship_issue_investigation.csv"
report.to_csv(output, index=False)

print("=" * 60)
print("NEXUS - RELATIONSHIP ISSUE INVESTIGATION")
print("=" * 60)

if report.empty:
    print("No issues found.")
else:
    print(report.groupby("issue").size().to_string())

print("\nDetailed records:", len(report))
print("Report saved at:", output)
