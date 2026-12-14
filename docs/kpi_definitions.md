# KPI Definitions & Business Formulas

**Project:** Sales Performance Dashboard  
**Dataset Scope:** `9,993` cleaned transaction line items (`2014-01-03` to `2017-12-30`)

All six core KPIs use consistent definitions across Python (`src/sales_analysis.py`), Oracle SQL (`sql/`), and Power BI (`powerbi/dax_measures.md`).

| # | KPI Name | Formula | Python / SQL / Power BI DAX | Verified Python/CSV Value | Business Importance |
|---|---|---|---|---|---|
| 1 | **Total Sales** | Sum of `sales` | `df['sales'].sum()` / `SUM(sales)` / `SUM(fact_sales[sales])` | **`$2,296,919.49`** (`$2,296,919.4883`) | Tracks overall top-line revenue across all orders. |
| 2 | **Total Orders** | Count of unique `order_id` | `df['order_id'].nunique()` / `COUNT(DISTINCT order_id)` / `DISTINCTCOUNT(fact_sales[order_id])` | **`5,009`** | Counts distinct customer orders (one order can have multiple line items). |
| 3 | **Total Quantity** | Sum of `quantity` | `df['quantity'].sum()` / `SUM(quantity)` / `SUM(fact_sales[quantity])` | **`37,871`** | Tracks total physical units sold for inventory planning. |
| 4 | **Average Order Value (AOV)** | `Total Sales / Total Orders` | `total_sales / total_orders` / `SUM(sales) / NULLIF(COUNT(DISTINCT order_id), 0)` / `DIVIDE([Total Sales], [Total Orders], 0)` | **`$458.56`** (`$458.5585`) | Measures average revenue per order. |
| 5 | **Total Profit** | Sum of `profit` | `df['profit'].sum()` / `SUM(profit)` / `SUM(fact_sales[profit])` | **`$286,409.08`** (`$286,409.0805`) | Measures net earnings after discounts and product/shipping costs. |
| 6 | **Unique Products** | Distinct products in star schema | `dim_product['product_key'].nunique()` / `COUNT(DISTINCT product_key)` / `DISTINCTCOUNT(fact_sales[product_key])` | **`1,894`** *(1,862 distinct `product_id`s)* | Tracks product variety sold across regions and categories. |

*(Supporting metrics also computed in Python/SQL EDA: overall `Profit Margin % = 12.47%`, `Unique Customers = 793`, and cumulative running sales via `SUM() OVER (ORDER BY year, month_num)`.)*
