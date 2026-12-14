-- =============================================================================
-- 05_create_views.sql
-- Project: Sales Performance Dashboard (Retail and E-commerce)
-- Purpose: Reusable Oracle Views for Monthly, Regional, and Product Analysis
-- Compatibility: Works in both Oracle 11g and Oracle 12c+
-- =============================================================================

-- 1. View: Monthly Sales Trend
CREATE OR REPLACE VIEW vw_monthly_sales AS
SELECT
    d.year,
    d.quarter_label,
    d.month_num,
    d.month_name,
    d.month_abbr,
    d.year_month,
    COUNT(DISTINCT f.order_id)                                     AS total_orders,
    SUM(f.quantity)                                                AS total_quantity,
    ROUND(SUM(f.sales), 4)                                         AS total_sales,
    ROUND(SUM(f.profit), 4)                                        AS total_profit,
    ROUND(SUM(f.sales) / NULLIF(COUNT(DISTINCT f.order_id), 0), 4) AS avg_order_value
FROM fact_sales f
INNER JOIN dim_date d
    ON f.order_date_key = d.date_key
GROUP BY
    d.year,
    d.quarter_label,
    d.month_num,
    d.month_name,
    d.month_abbr,
    d.year_month;

-- 2. View: Regional Sales Summary
CREATE OR REPLACE VIEW vw_regional_sales AS
SELECT
    r.region,
    COUNT(DISTINCT f.order_id)                                AS total_orders,
    SUM(f.quantity)                                           AS total_quantity,
    ROUND(SUM(f.sales), 4)                                    AS total_sales,
    ROUND(SUM(f.profit), 4)                                   AS total_profit,
    ROUND(SUM(f.profit) * 100.0 / NULLIF(SUM(f.sales), 0), 2) AS profit_margin_pct
FROM fact_sales f
INNER JOIN dim_region r
    ON f.region_key = r.region_key
GROUP BY
    r.region;

-- 3. View: Product Performance Summary (with RANK() window function)
CREATE OR REPLACE VIEW vw_product_performance AS
SELECT
    p.product_name,
    p.category,
    p.sub_category,
    COUNT(DISTINCT f.order_id) AS total_orders,
    SUM(f.quantity)            AS total_quantity,
    ROUND(SUM(f.sales), 4)     AS total_sales,
    ROUND(SUM(f.profit), 4)    AS total_profit,
    RANK() OVER (ORDER BY SUM(f.sales) DESC) AS sales_rank
FROM fact_sales f
INNER JOIN dim_product p
    ON f.product_key = p.product_key
GROUP BY
    p.product_name,
    p.category,
    p.sub_category;

-- 4. View: Top 10 Products by Sales (works in both Oracle 11g and 12c+)
CREATE OR REPLACE VIEW vw_top_10_products AS
SELECT
    sales_rank,
    product_name,
    category,
    sub_category,
    total_orders,
    total_quantity,
    total_sales,
    total_profit
FROM vw_product_performance
WHERE sales_rank <= 10;

-- Quick test queries after creating views:
-- SELECT * FROM vw_monthly_sales ORDER BY year, month_num;
-- SELECT * FROM vw_regional_sales ORDER BY total_sales DESC;
-- SELECT * FROM vw_top_10_products ORDER BY sales_rank;
