-- =============================================================================
-- 06_validation_queries.sql
-- Project: Sales Performance Dashboard (Retail and E-commerce)
-- Purpose: Reconcile Oracle Tables against Cleaned CSV ($2,296,919.4883)
--          and Raw CSV ($2,297,200.8603)
-- Compatibility: Works in both Oracle 11g and Oracle 12c+
-- =============================================================================

-- 1. Fact & Dimension Row Count Reconciliation
SELECT
    table_name,
    expected_rows,
    loaded_rows,
    CASE
        WHEN loaded_rows = expected_rows THEN 'PASS'
        ELSE 'FAIL'
    END AS row_count_status
FROM (
    SELECT 'DIM_DATE'     AS table_name, 1434 AS expected_rows, COUNT(*) AS loaded_rows FROM dim_date
    UNION ALL
    SELECT 'DIM_PRODUCT'  AS table_name, 1894 AS expected_rows, COUNT(*) AS loaded_rows FROM dim_product
    UNION ALL
    SELECT 'DIM_REGION'   AS table_name,  632 AS expected_rows, COUNT(*) AS loaded_rows FROM dim_region
    UNION ALL
    SELECT 'DIM_CUSTOMER' AS table_name,  793 AS expected_rows, COUNT(*) AS loaded_rows FROM dim_customer
    UNION ALL
    SELECT 'FACT_SALES'   AS table_name, 9993 AS expected_rows, COUNT(*) AS loaded_rows FROM fact_sales
) row_counts
ORDER BY table_name;

-- 2. Primary Key Uniqueness Check (duplicate_pk_count should be 0 for all 5 tables)
SELECT
    table_name,
    total_rows,
    distinct_pk_count,
    (total_rows - distinct_pk_count) AS duplicate_pk_count,
    CASE
        WHEN total_rows = distinct_pk_count AND total_rows > 0 THEN 'PASS'
        ELSE 'FAIL'
    END AS pk_uniqueness_status
FROM (
    SELECT 'DIM_DATE'     AS table_name, COUNT(*) AS total_rows, COUNT(DISTINCT date_key)     AS distinct_pk_count FROM dim_date
    UNION ALL
    SELECT 'DIM_PRODUCT'  AS table_name, COUNT(*) AS total_rows, COUNT(DISTINCT product_key)  AS distinct_pk_count FROM dim_product
    UNION ALL
    SELECT 'DIM_REGION'   AS table_name, COUNT(*) AS total_rows, COUNT(DISTINCT region_key)   AS distinct_pk_count FROM dim_region
    UNION ALL
    SELECT 'DIM_CUSTOMER' AS table_name, COUNT(*) AS total_rows, COUNT(DISTINCT customer_key) AS distinct_pk_count FROM dim_customer
    UNION ALL
    SELECT 'FACT_SALES'   AS table_name, COUNT(*) AS total_rows, COUNT(DISTINCT sales_id)     AS distinct_pk_count FROM fact_sales
) pk_checks
ORDER BY table_name;

-- 3. Foreign Key Integrity Check (all orphan counts must be 0)
SELECT
    SUM(CASE WHEN d_ord.date_key IS NULL THEN 1 ELSE 0 END) AS orphan_order_dates,
    SUM(CASE WHEN d_shp.date_key IS NULL THEN 1 ELSE 0 END) AS orphan_ship_dates,
    SUM(CASE WHEN p.product_key  IS NULL THEN 1 ELSE 0 END) AS orphan_products,
    SUM(CASE WHEN r.region_key   IS NULL THEN 1 ELSE 0 END) AS orphan_regions,
    SUM(CASE WHEN c.customer_key IS NULL THEN 1 ELSE 0 END) AS orphan_customers
FROM fact_sales f
LEFT JOIN dim_date d_ord ON f.order_date_key = d_ord.date_key
LEFT JOIN dim_date d_shp ON f.ship_date_key  = d_shp.date_key
LEFT JOIN dim_product p  ON f.product_key    = p.product_key
LEFT JOIN dim_region r   ON f.region_key     = r.region_key
LEFT JOIN dim_customer c ON f.customer_key   = c.customer_key;

-- 4. Total Sales Reconciliation (Must match Raw CSV within 0.1% and Cleaned CSV exactly)
SELECT
    2297200.8603          AS raw_csv_total_sales,
    2296919.4883          AS cleaned_csv_total_sales,
    ROUND(SUM(sales), 4)  AS oracle_total_sales,
    ROUND(
        ABS(2297200.8603 - SUM(sales)) / 2297200.8603 * 100,
        6
    ) AS pct_diff_vs_raw,
    ROUND(
        ABS(2296919.4883 - SUM(sales)) / 2296919.4883 * 100,
        6
    ) AS pct_diff_vs_cleaned,
    CASE
        WHEN ABS(2297200.8603 - SUM(sales)) / 2297200.8603 * 100 <= 0.1
         AND ROUND(SUM(sales), 4) = 2296919.4883
        THEN 'PASS'
        ELSE 'FAIL'
    END AS sales_reconciliation_status
FROM fact_sales;

-- 5. Top 10 Products Verification (compare with Python top_10_products.csv)
SELECT *
FROM vw_top_10_products
ORDER BY sales_rank;

-- 6. Monthly Sales Verification (48 months: 2014-01 through 2017-12)
SELECT
    year_month,
    total_orders,
    total_quantity,
    total_sales,
    total_profit
FROM vw_monthly_sales
ORDER BY year_month;
