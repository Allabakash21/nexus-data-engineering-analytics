
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

ECOM = BASE / "data/raw/ecommerce"
MKT = BASE / "data/raw/marketing"
REPORTS = BASE / "reports"

REPORTS.mkdir(exist_ok=True)

# A. Investigate duplicate review IDs
reviews = pd.read_csv(
    ECOM / "olist_order_reviews_dataset.csv"
)

duplicate_ids = reviews[
    reviews.duplicated("review_id", keep=False)
].sort_values("review_id")

duplicate_ids.to_csv(
    REPORTS / "08_duplicate_review_details.csv",
    index=False
)

# B. Investigate untranslated categories
products = pd.read_csv(
    ECOM / "olist_products_dataset.csv"
)

translations = pd.read_csv(
    ECOM / "product_category_name_translation.csv"
)

valid_categories = set(
    translations["product_category_name"].dropna()
)

untranslated = products[
    products["product_category_name"].notna()
    & ~products["product_category_name"].isin(valid_categories)
]

untranslated.to_csv(
    REPORTS / "09_untranslated_category_details.csv",
    index=False
)

# C. Investigate unmatched sellers
deals = pd.read_csv(
    MKT / "olist_closed_deals_dataset.csv"
)

sellers = pd.read_csv(
    ECOM / "olist_sellers_dataset.csv"
)

seller_ids = set(sellers["seller_id"].dropna())

unmatched = deals[
    deals["seller_id"].notna()
    & ~deals["seller_id"].isin(seller_ids)
]

unmatched.to_csv(
    REPORTS / "10_unmatched_seller_details.csv",
    index=False
)

# Summary
print("=" * 60)
print("NEXUS - DEEP RELATIONSHIP ANALYSIS")
print("=" * 60)

print("Duplicate review records:", len(duplicate_ids))
print("Distinct duplicate review IDs:",
      duplicate_ids["review_id"].nunique())

print("Untranslated category records:", len(untranslated))
print("Distinct untranslated categories:",
      untranslated["product_category_name"].nunique())

print("Unmatched seller records:", len(unmatched))

print("\nThree detailed reports generated successfully.")
