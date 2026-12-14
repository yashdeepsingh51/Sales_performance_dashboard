-- =============================================================================
-- 04_advanced_queries.sql
-- Project: Sales Performance Dashboard (Retail and E-commerce)
-- Purpose: Beginner-friendly demonstration of HAVING and Window Functions
--          (ROW_NUMBER, RANK, and SUM() OVER())
-- Compatibility: Works in both Oracle 11g and Oracle 12c+
-- =============================================================================

-- 1. GROUP BY + HAVING: Sub-Categories losing money (negative total profit)
--    Helps management spot problem sub-categories such as Tables and Bookcases
SELECT
    p.category,
    p.sub_category,
    COUNT(DISTINCT f.order_id) AS total_orders,
    SUM(f.quantity)            AS total_units,
    ROUND(SUM(f.sales), 2)     AS total_sales,
    ROUND(SUM(f.profit), 2)    AS total_profit
FROM fact_sales f
INNER JOIN dim_product p
    ON f.product_key = p.product_key
GROUP BY
    p.category,
    p.sub_category
HAVING
    SUM(f.profit) < 0
ORDER BY
    total_profit ASC;

-- 2. Window Functions: ROW_NUMBER() and RANK()
--    Ranks all 17 Sub-Categories by total sales (both inside each Category and overall)
SELECT
    p.category,
    p.sub_category,
    ROUND(SUM(f.sales), 2) AS total_sales,
    ROW_NUMBER() OVER (
        PARTITION BY p.category
        ORDER BY SUM(f.sales) DESC
    ) AS rank_within_category,
    RANK() OVER (
        ORDER BY SUM(f.sales) DESC
    ) AS overall_sales_rank
FROM fact_sales f
INNER JOIN dim_product p
    ON f.product_key = p.product_key
GROUP BY
    p.category,
    p.sub_category
ORDER BY
    p.category,
    rank_within_category;

-- 3. Simple Window Running Total: SUM() OVER()
--    Calculates cumulative monthly sales from 2014-01 through 2017-12
SELECT
    year,
    month_num,
    year_month,
    monthly_sales,
    ROUND(
        SUM(monthly_sales) OVER (ORDER BY year, month_num),
        2
    ) AS running_total_sales
FROM (
    SELECT
        d.year,
        d.month_num,
        d.year_month,
        ROUND(SUM(f.sales), 2) AS monthly_sales
    FROM fact_sales f
    INNER JOIN dim_date d
        ON f.order_date_key = d.date_key
    GROUP BY
        d.year,
        d.month_num,
        d.year_month
) monthly_totals
ORDER BY
    year,
    month_num;
