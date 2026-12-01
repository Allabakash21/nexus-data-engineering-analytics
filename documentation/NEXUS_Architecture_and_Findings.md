# NEXUS — End-to-End Data Science & Analytics Platform

## 1. Architecture Overview
1. **Data Sources (`data/raw/`)**: Olist E-Commerce (9 tables, 99,441 orders, 112,650 items) + Marketing Funnel (8,000 MQLs, 842 closed deals).
2. **Data Audit (`python/01–07`, `reports/01–11`)**: Automated profiling covering missing values, 261,831 duplicate geolocation rows, 814 duplicate review IDs, 610 missing/13 untranslated product categories, 462 closed-deal sellers not yet active in e-commerce, and 8,016 timestamp anomalies.
3. **Data Engineering & Star Schema (`python/08_data_cleaning_and_star_schema.py`, `data/curated/`)**:
   - Deduplicated `dim_geography` (19,015 zip prefixes), translated `dim_products` (32,951 SKUs), `dim_customers` (99,441 rows / 96,096 unique), `dim_sellers` (3,095), `dim_date` (802 days).
   - Fact tables: `fact_orders`, `fact_order_items`, `fact_payments`, `fact_reviews`, `fact_marketing_funnel`.
   - Flagged `has_date_anomaly` rather than silently dropping orders so operational bottlenecks remain visible.
4. **PostgreSQL Warehouse (`sql/`)**: `01_nexus_star_schema_ddl.sql` + `02_nexus_analytical_views.sql`.
5. **Advanced Analytics & Leakage-Free ML (`python/09_advanced_analytics_and_ml.py`, `models/`)**:
   - **RFM & Cohort Retention**: Identified customer segments and repeat-purchase rate.
   - **Revenue Forecasting**: Ridge trend + seasonality model with 6-month forward forecast and ±12% confidence band.
   - **Leakage-Free Late-Delivery Classifier**: Random Forest trained strictly on purchase-time features (`order_purchase_timestamp < 2018-04-01`) and evaluated out-of-time (`>= 2018-04-01`), achieving **0.6815 ROC-AUC**.
   - **Anomaly Detection**: Isolation Forest on daily order volume & GMV.
6. **BI & Animated Dashboard (`dashboard/`, `powerbi/`)**:
   - Live animated, responsive 6-module web dashboard (`dashboard/index.html`) with ECharts 5, dark/light theme, and interactive What-If Decision Simulator.
   - Power BI theme, DAX measure library, and 6-page blueprint (`powerbi/`).
