-- =============================================================================
-- 01_create_tables.sql
-- Project: Sales Performance Dashboard (Retail and E-commerce)
-- Purpose: Create a simple Oracle Star Schema (4 Dimension Tables + 1 Fact Table)
-- Compatibility: Works in both Oracle 11g and Oracle 12c+
-- =============================================================================

-- If re-running this script on an existing schema, uncomment and run these DROP lines first:
-- DROP TABLE fact_sales;
-- DROP TABLE dim_date;
-- DROP TABLE dim_product;
-- DROP TABLE dim_region;
-- DROP TABLE dim_customer;

-- -----------------------------------------------------------------------------
-- 1. Dimension Table: DIM_DATE (1,434 rows)
-- Stores calendar dates for Order Date and Ship Date
-- -----------------------------------------------------------------------------
CREATE TABLE dim_date (
    date_key       NUMBER(8)     NOT NULL,
    full_date      DATE          NOT NULL,
    year           NUMBER(4)     NOT NULL,
    quarter_num    NUMBER(1)     NOT NULL,
    quarter_label  VARCHAR2(2)   NOT NULL,
    month_num      NUMBER(2)     NOT NULL,
    month_name     VARCHAR2(15)  NOT NULL,
    month_abbr     VARCHAR2(3)   NOT NULL,
    year_month     VARCHAR2(7)   NOT NULL,
    CONSTRAINT pk_dim_date PRIMARY KEY (date_key)
);

-- -----------------------------------------------------------------------------
-- 2. Dimension Table: DIM_PRODUCT (1,894 rows)
-- Uses surrogate product_key because some raw product_ids have >1 product_name
-- -----------------------------------------------------------------------------
CREATE TABLE dim_product (
    product_key    NUMBER(10)    NOT NULL,
    product_id     VARCHAR2(30)  NOT NULL,
    category       VARCHAR2(50)  NOT NULL,
    sub_category   VARCHAR2(50)  NOT NULL,
    product_name   VARCHAR2(250) NOT NULL,
    CONSTRAINT pk_dim_product PRIMARY KEY (product_key)
);

-- -----------------------------------------------------------------------------
-- 3. Dimension Table: DIM_REGION (632 rows)
-- postal_code is VARCHAR2(10) so leading zeros (like '01040') are not lost
-- -----------------------------------------------------------------------------
CREATE TABLE dim_region (
    region_key     NUMBER(10)    NOT NULL,
    region         VARCHAR2(30)  NOT NULL,
    country        VARCHAR2(50)  NOT NULL,
    state          VARCHAR2(50)  NOT NULL,
    city           VARCHAR2(60)  NOT NULL,
    postal_code    VARCHAR2(10)  NOT NULL,
    CONSTRAINT pk_dim_region PRIMARY KEY (region_key)
);

-- -----------------------------------------------------------------------------
-- 4. Dimension Table: DIM_CUSTOMER (793 rows)
-- -----------------------------------------------------------------------------
CREATE TABLE dim_customer (
    customer_key   NUMBER(10)    NOT NULL,
    customer_id    VARCHAR2(30)  NOT NULL,
    customer_name  VARCHAR2(100) NOT NULL,
    segment        VARCHAR2(30)  NOT NULL,
    CONSTRAINT pk_dim_customer PRIMARY KEY (customer_key)
);

-- -----------------------------------------------------------------------------
-- 5. Fact Table: FACT_SALES (9,993 rows)
-- One row per cleaned order line item; connects to all 4 dimension tables
-- -----------------------------------------------------------------------------
CREATE TABLE fact_sales (
    sales_id          NUMBER(10)    NOT NULL,
    row_id            NUMBER(10)    NOT NULL,
    order_id          VARCHAR2(30)  NOT NULL,
    order_date_key    NUMBER(8)     NOT NULL,
    ship_date_key     NUMBER(8)     NOT NULL,
    product_key       NUMBER(10)    NOT NULL,
    region_key        NUMBER(10)    NOT NULL,
    customer_key      NUMBER(10)    NOT NULL,
    ship_mode         VARCHAR2(30)  NOT NULL,
    sales             NUMBER(12, 4) NOT NULL,
    quantity          NUMBER(10)    NOT NULL,
    discount          NUMBER(5, 2)  NOT NULL,
    profit            NUMBER(12, 4) NOT NULL,
    shipping_days     NUMBER(5)     NOT NULL,
    profit_margin_pct NUMBER(10, 4),
    CONSTRAINT pk_fact_sales      PRIMARY KEY (sales_id),
    CONSTRAINT fk_fact_order_date FOREIGN KEY (order_date_key) REFERENCES dim_date (date_key),
    CONSTRAINT fk_fact_ship_date  FOREIGN KEY (ship_date_key)  REFERENCES dim_date (date_key),
    CONSTRAINT fk_fact_product    FOREIGN KEY (product_key)    REFERENCES dim_product (product_key),
    CONSTRAINT fk_fact_region     FOREIGN KEY (region_key)     REFERENCES dim_region (region_key),
    CONSTRAINT fk_fact_customer   FOREIGN KEY (customer_key)   REFERENCES dim_customer (customer_key)
);

-- Simple indexes on Foreign Keys to speed up JOIN queries
CREATE INDEX idx_fact_order_date ON fact_sales (order_date_key);
CREATE INDEX idx_fact_product    ON fact_sales (product_key);
CREATE INDEX idx_fact_region     ON fact_sales (region_key);
CREATE INDEX idx_fact_customer   ON fact_sales (customer_key);
