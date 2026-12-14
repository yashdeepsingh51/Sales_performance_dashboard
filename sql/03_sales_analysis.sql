-- =============================================================================
-- 03_sales_analysis.sql
-- Project: Sales Performance Dashboard (Retail and E-commerce)
-- Purpose: Core Sales Analysis Queries using INNER JOIN, GROUP BY, and ORDER BY
-- Compatibility: Works in both Oracle 11g and Oracle 12c+
-- =============================================================================

-- 1. Overall KPI Summary (Total Sales, Orders, Units, AOV, Total Profit)
SELECT
    ROUND(SUM(sales), 2)                                       AS total_sales,
    COUNT(DISTINCT order_id)                                   AS total_orders,
    SUM(quantity)                                              AS total_quantity_sold,
    ROUND(SUM(sales) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS average_order_value,
    ROUND(SUM(profit), 2)                                      AS total_profit
FROM fact_sales;

-- 2. Monthly Sales Trend (ordered chronologically)
SELECT
    d.year,
    d.month_num,
    d.month_abbr,
    d.year_month,
    COUNT(DISTINCT f.order_id) AS total_orders,
    SUM(f.quantity)            AS total_quantity,
    ROUND(SUM(f.sales), 2)     AS monthly_sales,
    ROUND(SUM(f.profit), 2)    AS monthly_profit
FROM fact_sales f
INNER JOIN dim_date d
    ON f.order_date_key = d.date_key
GROUP BY
    d.year,
    d.month_num,
    d.month_abbr,
    d.year_month
ORDER BY
    d.year,
    d.month_num;

-- 3. Yearly Sales Trend
SELECT
    d.year,
    COUNT(DISTINCT f.order_id) AS total_orders,
    SUM(f.quantity)            AS total_quantity,
    ROUND(SUM(f.sales), 2)     AS yearly_sales,
    ROUND(SUM(f.profit), 2)    AS yearly_profit
FROM fact_sales f
INNER JOIN dim_date d
    ON f.order_date_key = d.date_key
GROUP BY
    d.year
ORDER BY
    d.year;

-- 4. Regional Sales Comparison (highest to lowest sales)
SELECT
    r.region,
    COUNT(DISTINCT f.order_id) AS total_orders,
    SUM(f.quantity)            AS total_quantity,
    ROUND(SUM(f.sales), 2)     AS regional_sales,
    ROUND(SUM(f.profit), 2)    AS regional_profit,
    ROUND(SUM(f.profit) * 100.0 / NULLIF(SUM(f.sales), 0), 2) AS profit_margin_pct
FROM fact_sales f
INNER JOIN dim_region r
    ON f.region_key = r.region_key
GROUP BY
    r.region
ORDER BY
    regional_sales DESC;

-- 5. Category-wise Sales and Profit
SELECT
    p.category,
    COUNT(DISTINCT f.order_id) AS total_orders,
    SUM(f.quantity)            AS total_quantity,
    ROUND(SUM(f.sales), 2)     AS category_sales,
    ROUND(SUM(f.profit), 2)    AS category_profit,
    ROUND(SUM(f.profit) * 100.0 / NULLIF(SUM(f.sales), 0), 2) AS profit_margin_pct
FROM fact_sales f
INNER JOIN dim_product p
    ON f.product_key = p.product_key
GROUP BY
    p.category
ORDER BY
    category_sales DESC;

-- 6. Top 10 Products by Sales (works in both Oracle 11g and 12c+)
SELECT
    sales_rank,
    product_name,
    category,
    sub_category,
    total_orders,
    total_quantity,
    total_sales,
    total_profit
FROM (
    SELECT
        p.product_name,
        p.category,
        p.sub_category,
        COUNT(DISTINCT f.order_id) AS total_orders,
        SUM(f.quantity)            AS total_quantity,
        ROUND(SUM(f.sales), 2)     AS total_sales,
        ROUND(SUM(f.profit), 2)    AS total_profit,
        RANK() OVER (ORDER BY SUM(f.sales) DESC) AS sales_rank
    FROM fact_sales f
    INNER JOIN dim_product p
        ON f.product_key = p.product_key
    GROUP BY
        p.product_name,
        p.category,
        p.sub_category
) ranked_products
WHERE sales_rank <= 10
ORDER BY sales_rank;
