-- ============================================================================
-- NEXUS Enterprise Analytics Platform - Analytical Views
-- ============================================================================

SET search_path TO nexus, public;

-- 1. Executive Monthly KPIs
CREATE OR REPLACE VIEW vw_executive_monthly_kpis AS
SELECT
    d.year_month,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(DISTINCT o.customer_unique_id) AS active_customers,
    SUM(o.items_revenue) AS items_revenue,
    SUM(o.freight_revenue) AS freight_revenue,
    SUM(o.gross_order_value) AS gross_revenue,
    ROUND(AVG(NULLIF(o.gross_order_value, 0)), 2) AS avg_order_value,
    ROUND(100.0 * AVG(o.is_late_delivery), 2) AS late_delivery_pct,
    ROUND(100.0 * AVG(o.is_canceled_or_unavailable), 2) AS cancellation_pct,
    ROUND(AVG(o.review_score), 2) AS avg_review_score
FROM fact_orders o
JOIN dim_date d ON o.order_date_key = d.date_key
GROUP BY d.year_month
ORDER BY d.year_month;

-- 2. Category Performance & Freight Burden
CREATE OR REPLACE VIEW vw_product_category_performance AS
SELECT
    p.category_en,
    p.category_display,
    COUNT(*) AS units_sold,
    COUNT(DISTINCT i.order_id) AS order_count,
    COUNT(DISTINCT i.product_id) AS active_skus,
    SUM(i.price) AS product_revenue,
    SUM(i.freight_value) AS freight_revenue,
    SUM(i.total_item_value) AS total_gmv,
    ROUND(AVG(i.price), 2) AS avg_unit_price,
    ROUND(100.0 * SUM(i.freight_value) / NULLIF(SUM(i.total_item_value), 0), 2) AS freight_share_pct,
    ROUND(AVG(o.review_score), 2) AS avg_review_score,
    ROUND(100.0 * AVG(o.is_late_delivery), 2) AS late_delivery_pct
FROM fact_order_items i
JOIN dim_products p ON i.product_id = p.product_id
JOIN fact_orders o ON i.order_id = o.order_id
GROUP BY p.category_en, p.category_display
ORDER BY total_gmv DESC;

-- 3. Seller Performance Scorecard
CREATE OR REPLACE VIEW vw_seller_scorecard AS
SELECT
    s.seller_id,
    s.seller_state,
    s.seller_region,
    s.from_marketing_funnel,
    s.business_segment,
    COUNT(DISTINCT i.order_id) AS total_orders,
    COUNT(*) AS total_items_sold,
    SUM(i.price) AS items_revenue,
    SUM(i.total_item_value) AS total_gmv,
    ROUND(AVG(o.delivery_days), 2) AS avg_delivery_days,
    ROUND(100.0 * AVG(o.is_late_delivery), 2) AS late_delivery_pct,
    ROUND(AVG(o.review_score), 2) AS avg_review_score
FROM fact_order_items i
JOIN dim_sellers s ON i.seller_id = s.seller_id
JOIN fact_orders o ON i.order_id = o.order_id
GROUP BY s.seller_id, s.seller_state, s.seller_region, s.from_marketing_funnel, s.business_segment
ORDER BY total_gmv DESC;

-- 4. Marketing Funnel Conversion by Origin
CREATE OR REPLACE VIEW vw_marketing_funnel_by_origin AS
SELECT
    origin,
    COUNT(*) AS total_mqls,
    SUM(is_closed_deal) AS closed_deals,
    ROUND(100.0 * SUM(is_closed_deal) / NULLIF(COUNT(*), 0), 2) AS conversion_rate_pct,
    SUM(is_active_ecommerce_seller) AS active_sellers,
    ROUND(AVG(days_to_close), 1) AS avg_days_to_close
FROM fact_marketing_funnel
GROUP BY origin
ORDER BY total_mqls DESC;
