-- =============================================================================
-- 02_load_data.sql
-- Project: Sales Performance Dashboard (Retail and E-commerce)
-- Purpose: Guide to import the 5 processed CSV files in Oracle SQL Developer
--          and verify loaded row counts and totals.
-- =============================================================================

/*
HOW TO IMPORT THE 5 CSV FILES IN ORACLE SQL DEVELOPER:
1. Run `sql/01_create_tables.sql` first so all 5 tables already exist.
   (Do NOT use "Create New Table" during CSV import, or postal_code leading
    zeros will be lost.)
2. In SQL Developer's left Connections panel, expand your user -> "Tables".
3. Import the 4 Dimension tables FIRST, then FACT_SALES last (because of Foreign Keys):
     1) DIM_DATE     <- data/processed/dim_date.csv     (1,434 rows)
     2) DIM_PRODUCT  <- data/processed/dim_product.csv  (1,894 rows)
     3) DIM_REGION   <- data/processed/dim_region.csv   (  632 rows)
     4) DIM_CUSTOMER <- data/processed/dim_customer.csv (  793 rows)
     5) FACT_SALES   <- data/processed/fact_sales.csv   (9,993 rows)
4. For each table:
   - Right-click the table name -> Click "Import Data..."
   - Select the CSV file, set Encoding = UTF-8, Header = Checked -> Next
   - Import Method = Insert -> Next -> Select all columns -> Next
   - Check column mapping:
       * For DIM_DATE, set FULL_DATE Date Format = YYYY-MM-DD
       * For DIM_REGION, keep POSTAL_CODE mapped as String/VARCHAR2
   - Click Next -> Finish.
*/

-- Post-load check 1: Confirm row counts in all 5 tables
SELECT 'DIM_DATE'     AS table_name, COUNT(*) AS loaded_rows FROM dim_date
UNION ALL
SELECT 'DIM_PRODUCT'  AS table_name, COUNT(*) AS loaded_rows FROM dim_product
UNION ALL
SELECT 'DIM_REGION'   AS table_name, COUNT(*) AS loaded_rows FROM dim_region
UNION ALL
SELECT 'DIM_CUSTOMER' AS table_name, COUNT(*) AS loaded_rows FROM dim_customer
UNION ALL
SELECT 'FACT_SALES'   AS table_name, COUNT(*) AS loaded_rows FROM fact_sales;

-- Post-load check 2: Quick check of total sales, orders, units, and date range
SELECT
    COUNT(*)                   AS total_rows,
    COUNT(DISTINCT f.order_id) AS total_orders,
    SUM(f.quantity)            AS total_quantity,
    ROUND(SUM(f.sales), 4)     AS total_sales,
    ROUND(SUM(f.profit), 4)    AS total_profit,
    MIN(d.full_date)           AS first_order_date,
    MAX(d.full_date)           AS last_order_date
FROM fact_sales f
INNER JOIN dim_date d
    ON f.order_date_key = d.date_key;
