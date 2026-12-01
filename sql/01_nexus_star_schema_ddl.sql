-- ============================================================================
-- NEXUS Enterprise Analytics Platform - PostgreSQL Star Schema DDL
-- ============================================================================

CREATE SCHEMA IF NOT EXISTS nexus;
SET search_path TO nexus, public;

-- ----------------------------------------------------------------------------
-- DIMENSION TABLES
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS dim_date (
    date_key        INTEGER PRIMARY KEY,
    full_date       DATE NOT NULL UNIQUE,
    year            SMALLINT NOT NULL,
    quarter         SMALLINT NOT NULL,
    year_quarter    VARCHAR(10) NOT NULL,
    month           SMALLINT NOT NULL,
    month_name      VARCHAR(10) NOT NULL,
    year_month      VARCHAR(7) NOT NULL,
    week_of_year    SMALLINT NOT NULL,
    day_of_week     SMALLINT NOT NULL,
    day_name        VARCHAR(10) NOT NULL,
    is_weekend      SMALLINT NOT NULL CHECK (is_weekend IN (0, 1))
);

CREATE TABLE IF NOT EXISTS dim_geography (
    zip_code_prefix INTEGER PRIMARY KEY,
    lat             DOUBLE PRECISION,
    lng             DOUBLE PRECISION,
    city            VARCHAR(100),
    state           VARCHAR(10),
    region          VARCHAR(30)
);

CREATE TABLE IF NOT EXISTS dim_customers (
    customer_id              VARCHAR(64) PRIMARY KEY,
    customer_unique_id       VARCHAR(64) NOT NULL,
    customer_zip_code_prefix INTEGER,
    customer_city            VARCHAR(100),
    customer_state           VARCHAR(10),
    customer_region          VARCHAR(30)
);

CREATE INDEX IF NOT EXISTS idx_dim_customers_unique ON dim_customers(customer_unique_id);
CREATE INDEX IF NOT EXISTS idx_dim_customers_state ON dim_customers(customer_state);

CREATE TABLE IF NOT EXISTS dim_products (
    product_id                 VARCHAR(64) PRIMARY KEY,
    category_pt                VARCHAR(120),
    category_en                VARCHAR(120),
    category_display           VARCHAR(120),
    product_name_length        NUMERIC(10,2),
    product_description_length NUMERIC(10,2),
    product_photos_qty         NUMERIC(10,2),
    product_weight_g           NUMERIC(12,2),
    product_length_cm          NUMERIC(10,2),
    product_height_cm          NUMERIC(10,2),
    product_width_cm           NUMERIC(10,2),
    product_volume_cm3         NUMERIC(14,2),
    has_missing_metadata       SMALLINT NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_dim_products_cat_en ON dim_products(category_en);

CREATE TABLE IF NOT EXISTS dim_sellers (
    seller_id              VARCHAR(64) PRIMARY KEY,
    seller_zip_code_prefix INTEGER,
    seller_city            VARCHAR(100),
    seller_state           VARCHAR(10),
    seller_region          VARCHAR(30),
    business_segment       VARCHAR(100),
    lead_type              VARCHAR(100),
    lead_behaviour_profile VARCHAR(100),
    business_type          VARCHAR(100),
    from_marketing_funnel  SMALLINT NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_dim_sellers_state ON dim_sellers(seller_state);

-- ----------------------------------------------------------------------------
-- FACT TABLES
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS fact_orders (
    order_id                      VARCHAR(64) PRIMARY KEY,
    customer_id                   VARCHAR(64) REFERENCES dim_customers(customer_id),
    order_status                  VARCHAR(30) NOT NULL,
    order_purchase_timestamp      TIMESTAMP NOT NULL,
    order_approved_at             TIMESTAMP,
    order_delivered_carrier_date  TIMESTAMP,
    order_delivered_customer_date TIMESTAMP,
    order_estimated_delivery_date TIMESTAMP,
    has_date_anomaly              SMALLINT NOT NULL DEFAULT 0,
    approval_hours                NUMERIC(10,2),
    carrier_handover_hours        NUMERIC(10,2),
    delivery_days                 NUMERIC(10,2),
    estimated_delivery_days       NUMERIC(10,2),
    delivery_delay_days           NUMERIC(10,2),
    is_delivered                  SMALLINT NOT NULL DEFAULT 0,
    is_late_delivery              SMALLINT NOT NULL DEFAULT 0,
    is_canceled_or_unavailable    SMALLINT NOT NULL DEFAULT 0,
    order_date_key                INTEGER REFERENCES dim_date(date_key),
    customer_unique_id            VARCHAR(64),
    customer_state                VARCHAR(10),
    customer_region               VARCHAR(30),
    items_revenue                 NUMERIC(12,2) NOT NULL DEFAULT 0,
    freight_revenue               NUMERIC(12,2) NOT NULL DEFAULT 0,
    gross_order_value             NUMERIC(12,2) NOT NULL DEFAULT 0,
    item_count                    INTEGER NOT NULL DEFAULT 0,
    distinct_products             INTEGER NOT NULL DEFAULT 0,
    distinct_sellers              INTEGER NOT NULL DEFAULT 0,
    total_payment_value           NUMERIC(12,2) NOT NULL DEFAULT 0,
    payment_installments          INTEGER NOT NULL DEFAULT 0,
    payment_count                 INTEGER NOT NULL DEFAULT 0,
    primary_payment_type          VARCHAR(30),
    review_score                  NUMERIC(4,2),
    review_count                  INTEGER NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_fact_orders_date_key ON fact_orders(order_date_key);
CREATE INDEX IF NOT EXISTS idx_fact_orders_status ON fact_orders(order_status);
CREATE INDEX IF NOT EXISTS idx_fact_orders_cust_unique ON fact_orders(customer_unique_id);

CREATE TABLE IF NOT EXISTS fact_order_items (
    order_id            VARCHAR(64) REFERENCES fact_orders(order_id),
    order_item_id       INTEGER NOT NULL,
    product_id          VARCHAR(64) REFERENCES dim_products(product_id),
    seller_id           VARCHAR(64) REFERENCES dim_sellers(seller_id),
    shipping_limit_date TIMESTAMP,
    price               NUMERIC(12,2) NOT NULL,
    freight_value       NUMERIC(12,2) NOT NULL,
    total_item_value    NUMERIC(12,2) NOT NULL,
    customer_id         VARCHAR(64) REFERENCES dim_customers(customer_id),
    order_date_key      INTEGER REFERENCES dim_date(date_key),
    PRIMARY KEY (order_id, order_item_id)
);

CREATE INDEX IF NOT EXISTS idx_fact_items_product ON fact_order_items(product_id);
CREATE INDEX IF NOT EXISTS idx_fact_items_seller ON fact_order_items(seller_id);

CREATE TABLE IF NOT EXISTS fact_payments (
    order_id             VARCHAR(64) REFERENCES fact_orders(order_id),
    payment_sequential   INTEGER NOT NULL,
    payment_type         VARCHAR(30),
    payment_installments INTEGER,
    payment_value        NUMERIC(12,2),
    order_date_key       INTEGER REFERENCES dim_date(date_key),
    PRIMARY KEY (order_id, payment_sequential)
);

CREATE TABLE IF NOT EXISTS fact_reviews (
    review_id               VARCHAR(64) NOT NULL,
    order_id                VARCHAR(64) REFERENCES fact_orders(order_id),
    review_score            SMALLINT,
    review_comment_title    TEXT,
    review_comment_message  TEXT,
    review_creation_date    TIMESTAMP,
    review_answer_timestamp TIMESTAMP,
    has_comment             SMALLINT NOT NULL DEFAULT 0,
    review_text_length      INTEGER NOT NULL DEFAULT 0,
    sentiment_bucket        VARCHAR(20),
    PRIMARY KEY (review_id, order_id)
);

CREATE TABLE IF NOT EXISTS fact_marketing_funnel (
    mql_id                     VARCHAR(64) PRIMARY KEY,
    first_contact_date         DATE,
    landing_page_id            VARCHAR(64),
    origin                     VARCHAR(60),
    seller_id                  VARCHAR(64),
    sdr_id                     VARCHAR(64),
    sr_id                      VARCHAR(64),
    won_date                   DATE,
    business_segment           VARCHAR(100),
    lead_type                  VARCHAR(100),
    lead_behaviour_profile     VARCHAR(100),
    has_company                BOOLEAN,
    has_gtin                   BOOLEAN,
    average_stock              VARCHAR(60),
    business_type              VARCHAR(100),
    declared_product_catalog_size NUMERIC(12,2),
    declared_monthly_revenue   NUMERIC(14,2),
    is_closed_deal             SMALLINT NOT NULL DEFAULT 0,
    days_to_close              INTEGER,
    is_active_ecommerce_seller SMALLINT NOT NULL DEFAULT 0
);
