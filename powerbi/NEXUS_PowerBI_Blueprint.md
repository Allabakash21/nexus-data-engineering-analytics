# NEXUS Power BI Multi-Page Blueprint

## 1. Data Model (Star Schema)
Load all CSVs from `data/curated/` (or connect directly to PostgreSQL schema `nexus` created by `sql/01_nexus_star_schema_ddl.sql`):
- `dim_date[date_key]` -> `fact_orders[order_date_key]`, `fact_order_items[order_date_key]`, `fact_payments[order_date_key]` (1:*)
- `dim_customers[customer_id]` -> `fact_orders[customer_id]` (1:*)
- `dim_products[product_id]` -> `fact_order_items[product_id]` (1:*)
- `dim_sellers[seller_id]` -> `fact_order_items[seller_id]` (1:*)
- `fact_orders[order_id]` -> `fact_order_items[order_id]`, `fact_payments[order_id]`, `fact_reviews[order_id]` (1:*)

Import `powerbi/NEXUS_Theme.json` via **View -> Themes -> Browse for themes** and paste measures from `powerbi/NEXUS_DAX_Measures.dax`.

## 2. Six-Page Dashboard Layout
1. **01. Executive Intelligence**: KPI cards (`Gross GMV`, `Total Orders`, `Active Customers`, `Average Order Value`, `Avg Review Score`, `Late Delivery Rate %`), Monthly GMV & Orders combo chart, Payment Mix donut, Regional GMV vs Late % bar/line.
2. **02. Customer Intelligence**: Repeat Purchase Rate & CLV cards, RFM Segment breakdown (from `reports/12_customer_rfm_segments.csv`), Cohort Retention matrix.
3. **03. Product & Inventory**: Top Categories by GMV, Freight Share % risk bar chart, ABC Pareto table (from `reports/13_product_category_intelligence.csv`).
4. **04. Predictive Analytics**: 6-Month Revenue Forecast line chart, Late-Delivery Risk Model KPIs (ROC-AUC 0.6815, out-of-time validation `>= 2018-04-01`), Feature Importance bar chart.
5. **05. Decision Intelligence**: What-If parameter sliders (`Discount %`, `SLA Reduction %`), Simulated GMV card, Marketing Funnel Conversion by Origin (`fact_marketing_funnel`).
6. **06. Operations Intelligence**: On-Time Delivery %, Median Delivery Days, Order Status funnel, Seller Scorecard table (`reports/14_seller_scorecard.csv`), Review Sentiment breakdown.
