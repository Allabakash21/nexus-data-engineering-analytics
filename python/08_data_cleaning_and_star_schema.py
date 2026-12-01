"""
NEXUS Data Engineering Pipeline: Cleaning, Validation & Star Schema Construction
Resolves all issues identified in the profiling reports (01-11) and outputs:
  - data/processed/*.csv  (cleaned intermediate tables)
  - data/curated/*.csv    (star schema dimensions & facts for PostgreSQL, ML & BI)
"""

from pathlib import Path
import numpy as np
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_ECOM = PROJECT_DIR / "data" / "raw" / "ecommerce"
RAW_MKT = PROJECT_DIR / "data" / "raw" / "marketing"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"
CURATED_DIR = PROJECT_DIR / "data" / "curated"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
CURATED_DIR.mkdir(parents=True, exist_ok=True)

BRAZIL_REGION_MAP = {
    "AC": "North", "AP": "North", "AM": "North", "PA": "North", "RO": "North", "RR": "North", "TO": "North",
    "AL": "Northeast", "BA": "Northeast", "CE": "Northeast", "MA": "Northeast", "PB": "Northeast",
    "PE": "Northeast", "PI": "Northeast", "RN": "Northeast", "SE": "Northeast",
    "DF": "Center-West", "GO": "Center-West", "MT": "Center-West", "MS": "Center-West",
    "ES": "Southeast", "MG": "Southeast", "RJ": "Southeast", "SP": "Southeast",
    "PR": "South", "RS": "South", "SC": "South",
}

EXTRA_CATEGORY_TRANSLATIONS = {
    "pc_gamer": "pc_gamer",
    "portateis_cozinha_e_preparadores_de_alimentos": "kitchen_appliances_and_food_preparers",
    "unknown": "unknown",
}


def map_region(state_series: pd.Series) -> pd.Series:
    return state_series.astype(str).str.upper().str.strip().map(BRAZIL_REGION_MAP).fillna("Other")


def build_dim_geography() -> pd.DataFrame:
    print("[1/7] Building dim_geography (deduplicating 1M+ geolocation rows)...")
    geo = pd.read_csv(RAW_ECOM / "olist_geolocation_dataset.csv", low_memory=False)
    geo = geo.drop_duplicates()
    geo["geolocation_city"] = geo["geolocation_city"].astype(str).str.strip().str.lower()
    geo["geolocation_state"] = geo["geolocation_state"].astype(str).str.strip().str.upper()

    dim_geo = (
        geo.groupby("geolocation_zip_code_prefix", as_index=False)
        .agg(
            lat=("geolocation_lat", "median"),
            lng=("geolocation_lng", "median"),
            city=("geolocation_city", lambda s: s.mode().iloc[0] if not s.mode().empty else "unknown"),
            state=("geolocation_state", lambda s: s.mode().iloc[0] if not s.mode().empty else "UNK"),
        )
        .rename(columns={"geolocation_zip_code_prefix": "zip_code_prefix"})
    )
    dim_geo["region"] = map_region(dim_geo["state"])
    dim_geo.to_csv(PROCESSED_DIR / "geolocation_cleaned.csv", index=False)
    dim_geo.to_csv(CURATED_DIR / "dim_geography.csv", index=False)
    print(f"      -> dim_geography: {len(dim_geo):,} unique zip prefixes")
    return dim_geo


def build_dim_products() -> pd.DataFrame:
    print("[2/7] Building dim_products (translating categories & imputing dimensions)...")
    products = pd.read_csv(RAW_ECOM / "olist_products_dataset.csv", low_memory=False)
    trans = pd.read_csv(RAW_ECOM / "product_category_name_translation.csv", low_memory=False)
    trans_map = dict(zip(trans["product_category_name"], trans["product_category_name_english"]))
    trans_map.update(EXTRA_CATEGORY_TRANSLATIONS)

    products["product_category_name"] = products["product_category_name"].fillna("unknown").astype(str).str.strip()
    products["category_en"] = (
        products["product_category_name"]
        .map(trans_map)
        .fillna(products["product_category_name"])
        .astype(str)
    )
    products["category_display"] = products["category_en"].str.replace("_", " ").str.title()

    numeric_cols = [
        "product_name_lenght", "product_description_lenght", "product_photos_qty",
        "product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm"
    ]
    products["has_missing_metadata"] = products[numeric_cols].isna().any(axis=1).astype(int)
    for col in numeric_cols:
        cat_med = products.groupby("category_en")[col].transform("median")
        products[col] = products[col].fillna(cat_med).fillna(products[col].median())

    products["product_volume_cm3"] = (
        products["product_length_cm"] * products["product_height_cm"] * products["product_width_cm"]
    ).round(2)

    dim_products = products.rename(columns={
        "product_category_name": "category_pt",
        "product_name_lenght": "product_name_length",
        "product_description_lenght": "product_description_length",
    })[
        [
            "product_id", "category_pt", "category_en", "category_display",
            "product_name_length", "product_description_length", "product_photos_qty",
            "product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm",
            "product_volume_cm3", "has_missing_metadata"
        ]
    ]
    dim_products.to_csv(PROCESSED_DIR / "products_cleaned.csv", index=False)
    dim_products.to_csv(CURATED_DIR / "dim_products.csv", index=False)
    print(f"      -> dim_products: {len(dim_products):,} products")
    return dim_products


def build_dim_customers() -> pd.DataFrame:
    print("[3/7] Building dim_customers...")
    customers = pd.read_csv(RAW_ECOM / "olist_customers_dataset.csv", low_memory=False)
    customers["customer_city"] = customers["customer_city"].astype(str).str.strip().str.lower()
    customers["customer_state"] = customers["customer_state"].astype(str).str.strip().str.upper()
    customers["customer_region"] = map_region(customers["customer_state"])
    customers.to_csv(PROCESSED_DIR / "customers_cleaned.csv", index=False)
    customers.to_csv(CURATED_DIR / "dim_customers.csv", index=False)
    print(f"      -> dim_customers: {len(customers):,} rows ({customers['customer_unique_id'].nunique():,} unique customers)")
    return customers


def build_marketing_and_sellers():
    print("[4/7] Building fact_marketing_funnel & dim_sellers...")
    sellers = pd.read_csv(RAW_ECOM / "olist_sellers_dataset.csv", low_memory=False)
    sellers["seller_city"] = sellers["seller_city"].astype(str).str.strip().str.lower()
    sellers["seller_state"] = sellers["seller_state"].astype(str).str.strip().str.upper()
    sellers["seller_region"] = map_region(sellers["seller_state"])

    mql = pd.read_csv(RAW_MKT / "olist_marketing_qualified_leads_dataset.csv", low_memory=False)
    deals = pd.read_csv(RAW_MKT / "olist_closed_deals_dataset.csv", low_memory=False)

    mql["first_contact_date"] = pd.to_datetime(mql["first_contact_date"], errors="coerce")
    mql["origin"] = mql["origin"].fillna("unknown").astype(str)
    deals["won_date"] = pd.to_datetime(deals["won_date"], errors="coerce")

    funnel = mql.merge(deals, on="mql_id", how="left")
    funnel["is_closed_deal"] = funnel["seller_id"].notna().astype(int)
    funnel["days_to_close"] = (funnel["won_date"] - funnel["first_contact_date"]).dt.days
    funnel["days_to_close"] = funnel["days_to_close"].where(funnel["days_to_close"] >= 0, np.nan)
    active_seller_ids = set(sellers["seller_id"])
    funnel["is_active_ecommerce_seller"] = funnel["seller_id"].isin(active_seller_ids).astype(int)

    funnel.to_csv(PROCESSED_DIR / "marketing_funnel_cleaned.csv", index=False)
    funnel.to_csv(CURATED_DIR / "fact_marketing_funnel.csv", index=False)

    deal_attrs = deals[
        ["seller_id", "business_segment", "lead_type", "lead_behaviour_profile", "business_type"]
    ].drop_duplicates(subset=["seller_id"])
    dim_sellers = sellers.merge(deal_attrs, on="seller_id", how="left")
    dim_sellers["from_marketing_funnel"] = dim_sellers["business_segment"].notna().astype(int)
    dim_sellers["business_segment"] = dim_sellers["business_segment"].fillna("organic_or_legacy")
    dim_sellers["lead_type"] = dim_sellers["lead_type"].fillna("organic_or_legacy")

    dim_sellers.to_csv(PROCESSED_DIR / "sellers_cleaned.csv", index=False)
    dim_sellers.to_csv(CURATED_DIR / "dim_sellers.csv", index=False)
    print(f"      -> fact_marketing_funnel: {len(funnel):,} MQLs ({funnel['is_closed_deal'].sum():,} closed)")
    print(f"      -> dim_sellers: {len(dim_sellers):,} sellers")
    return dim_sellers, funnel


def build_reviews() -> pd.DataFrame:
    print("[5/7] Building fact_reviews (resolving duplicate review IDs & sentiment)...")
    reviews = pd.read_csv(RAW_ECOM / "olist_order_reviews_dataset.csv", low_memory=False)
    reviews["review_creation_date"] = pd.to_datetime(reviews["review_creation_date"], errors="coerce")
    reviews["review_answer_timestamp"] = pd.to_datetime(reviews["review_answer_timestamp"], errors="coerce")

    # Deduplicate on (review_id, order_id) while preserving multi-order reviews cleanly
    reviews = reviews.drop_duplicates(subset=["review_id", "order_id"])
    reviews["review_comment_title"] = reviews["review_comment_title"].fillna("")
    reviews["review_comment_message"] = reviews["review_comment_message"].fillna("")
    reviews["has_comment"] = (reviews["review_comment_message"].str.strip() != "").astype(int)
    reviews["review_text_length"] = reviews["review_comment_message"].str.len()
    reviews["sentiment_bucket"] = np.select(
        [reviews["review_score"] >= 4, reviews["review_score"] == 3, reviews["review_score"] <= 2],
        ["Positive", "Neutral", "Negative"],
        default="Unknown",
    )

    reviews.to_csv(PROCESSED_DIR / "reviews_cleaned.csv", index=False)
    reviews.to_csv(CURATED_DIR / "fact_reviews.csv", index=False)
    print(f"      -> fact_reviews: {len(reviews):,} rows")
    return reviews


def build_orders_items_payments(customers: pd.DataFrame, reviews: pd.DataFrame):
    print("[6/7] Building fact_orders, fact_order_items, fact_payments...")
    orders = pd.read_csv(RAW_ECOM / "olist_orders_dataset.csv", low_memory=False)
    items = pd.read_csv(RAW_ECOM / "olist_order_items_dataset.csv", low_memory=False)
    payments = pd.read_csv(RAW_ECOM / "olist_order_payments_dataset.csv", low_memory=False)

    ts_cols = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for col in ts_cols:
        orders[col] = pd.to_datetime(orders[col], errors="coerce")

    # Flag date consistency anomalies instead of dropping records
    orders["has_date_anomaly"] = (
        (orders["order_approved_at"] < orders["order_purchase_timestamp"])
        | (orders["order_delivered_carrier_date"] < orders["order_purchase_timestamp"])
        | (orders["order_delivered_carrier_date"] < orders["order_approved_at"])
        | (orders["order_delivered_customer_date"] < orders["order_delivered_carrier_date"])
    ).fillna(False).astype(int)

    orders["approval_hours"] = (
        (orders["order_approved_at"] - orders["order_purchase_timestamp"]).dt.total_seconds() / 3600.0
    ).round(2)
    orders["carrier_handover_hours"] = (
        (orders["order_delivered_carrier_date"] - orders["order_purchase_timestamp"]).dt.total_seconds() / 3600.0
    ).round(2)
    orders["delivery_days"] = (
        (orders["order_delivered_customer_date"] - orders["order_purchase_timestamp"]).dt.total_seconds() / 86400.0
    ).round(2)
    orders["estimated_delivery_days"] = (
        (orders["order_estimated_delivery_date"] - orders["order_purchase_timestamp"]).dt.total_seconds() / 86400.0
    ).round(2)
    orders["delivery_delay_days"] = (
        (orders["order_delivered_customer_date"] - orders["order_estimated_delivery_date"]).dt.total_seconds() / 86400.0
    ).round(2)

    orders["is_delivered"] = (orders["order_status"] == "delivered").astype(int)
    orders["is_late_delivery"] = (
        (orders["order_status"] == "delivered") & (orders["delivery_delay_days"] > 0)
    ).astype(int)
    orders["is_canceled_or_unavailable"] = orders["order_status"].isin(["canceled", "unavailable"]).astype(int)
    orders["order_date_key"] = orders["order_purchase_timestamp"].dt.strftime("%Y%m%d").astype(int)

    # Order items enrichment
    items["shipping_limit_date"] = pd.to_datetime(items["shipping_limit_date"], errors="coerce")
    items["total_item_value"] = (items["price"] + items["freight_value"]).round(2)
    order_lookup = orders[["order_id", "customer_id", "order_date_key"]]
    fact_items = items.merge(order_lookup, on="order_id", how="left")
    fact_items.to_csv(PROCESSED_DIR / "order_items_cleaned.csv", index=False)
    fact_items.to_csv(CURATED_DIR / "fact_order_items.csv", index=False)

    # Payments enrichment
    fact_payments = payments.merge(orders[["order_id", "order_date_key"]], on="order_id", how="left")
    fact_payments.to_csv(PROCESSED_DIR / "payments_cleaned.csv", index=False)
    fact_payments.to_csv(CURATED_DIR / "fact_payments.csv", index=False)

    # Aggregate items, payments, reviews onto fact_orders
    item_agg = (
        items.groupby("order_id", as_index=False)
        .agg(
            items_revenue=("price", "sum"),
            freight_revenue=("freight_value", "sum"),
            gross_order_value=("total_item_value", "sum"),
            item_count=("order_item_id", "count"),
            distinct_products=("product_id", "nunique"),
            distinct_sellers=("seller_id", "nunique"),
        )
    )
    pay_agg = (
        payments.sort_values(["order_id", "payment_value"], ascending=[True, False])
        .groupby("order_id", as_index=False)
        .agg(
            total_payment_value=("payment_value", "sum"),
            payment_installments=("payment_installments", "max"),
            payment_count=("payment_sequential", "count"),
            primary_payment_type=("payment_type", "first"),
        )
    )
    rev_agg = (
        reviews.groupby("order_id", as_index=False)
        .agg(review_score=("review_score", "mean"), review_count=("review_id", "count"))
    )

    cust_lookup = customers[["customer_id", "customer_unique_id", "customer_state", "customer_region"]]
    fact_orders = (
        orders.merge(cust_lookup, on="customer_id", how="left")
        .merge(item_agg, on="order_id", how="left")
        .merge(pay_agg, on="order_id", how="left")
        .merge(rev_agg, on="order_id", how="left")
    )
    for col in ["items_revenue", "freight_revenue", "gross_order_value", "total_payment_value"]:
        fact_orders[col] = fact_orders[col].fillna(0.0).round(2)
    for col in ["item_count", "distinct_products", "distinct_sellers", "payment_installments", "payment_count", "review_count"]:
        fact_orders[col] = fact_orders[col].fillna(0).astype(int)

    fact_orders.to_csv(PROCESSED_DIR / "orders_cleaned.csv", index=False)
    fact_orders.to_csv(CURATED_DIR / "fact_orders.csv", index=False)
    print(f"      -> fact_orders: {len(fact_orders):,} orders")
    print(f"      -> fact_order_items: {len(fact_items):,} items")
    print(f"      -> fact_payments: {len(fact_payments):,} payments")
    return fact_orders


def build_dim_date(fact_orders: pd.DataFrame, funnel: pd.DataFrame) -> pd.DataFrame:
    print("[7/7] Building dim_date...")
    min_date = min(
        fact_orders["order_purchase_timestamp"].min(),
        funnel["first_contact_date"].min(),
    ).normalize()
    max_date = max(
        fact_orders["order_purchase_timestamp"].max(),
        funnel["won_date"].max(),
    ).normalize()

    dates = pd.date_range(start=min_date, end=max_date, freq="D")
    dim_date = pd.DataFrame({"full_date": dates})
    dim_date["date_key"] = dim_date["full_date"].dt.strftime("%Y%m%d").astype(int)
    dim_date["year"] = dim_date["full_date"].dt.year
    dim_date["quarter"] = dim_date["full_date"].dt.quarter
    dim_date["year_quarter"] = dim_date["year"].astype(str) + "-Q" + dim_date["quarter"].astype(str)
    dim_date["month"] = dim_date["full_date"].dt.month
    dim_date["month_name"] = dim_date["full_date"].dt.strftime("%b")
    dim_date["year_month"] = dim_date["full_date"].dt.strftime("%Y-%m")
    dim_date["week_of_year"] = dim_date["full_date"].dt.isocalendar().week.astype(int)
    dim_date["day_of_week"] = dim_date["full_date"].dt.dayofweek + 1
    dim_date["day_name"] = dim_date["full_date"].dt.strftime("%a")
    dim_date["is_weekend"] = dim_date["day_of_week"].isin([6, 7]).astype(int)

    dim_date.to_csv(CURATED_DIR / "dim_date.csv", index=False)
    print(f"      -> dim_date: {len(dim_date):,} calendar days ({min_date.date()} to {max_date.date()})")
    return dim_date


def main():
    print("\nNEXUS DATA ENGINEERING & STAR SCHEMA PIPELINE")
    print("=" * 60)
    build_dim_geography()
    build_dim_products()
    customers = build_dim_customers()
    _, funnel = build_marketing_and_sellers()
    reviews = build_reviews()
    fact_orders = build_orders_items_payments(customers, reviews)
    build_dim_date(fact_orders, funnel)
    print("=" * 60)
    print("Pipeline complete! Curated Star Schema written to:", CURATED_DIR)


if __name__ == "__main__":
    main()
