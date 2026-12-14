# Project Presentation Script, Screenshots & Workflow Guide

**Project:** Sales Performance Dashboard  
**Target Presentation Duration:** ~2 minutes 30 seconds  

---

## 1. Simple Explanation of the Complete Project Workflow

1. **Raw Data (`data/raw/Sample - Superstore.csv`):** Kept completely untouched (`9,994` rows, `$2,297,200.86` raw sales).
2. **Python Cleaning & EDA (`src/` + `notebooks/sales_analysis.ipynb`):** Reads the raw CSV using `cp1252` encoding, removes `1` confirmed exact duplicate (`Row ID 3407`), fixes dates (`YYYY-MM-DD`) and 5-digit postal codes (`449` rows), preserves legitimate negative-profit orders (`1,870` rows), exports `cleaned_superstore_sales.csv` plus 5 star-schema CSVs (`9,993` fact rows, `$2,296,919.49` sales), and passes `10/10` pytest checks.
3. **Oracle SQL Star Schema (`sql/`):** Stores the data in `FACT_SALES` linked to `DIM_DATE`, `DIM_PRODUCT`, `DIM_REGION`, and `DIM_CUSTOMER`; uses `INNER JOIN`, `GROUP BY`, `HAVING`, `ROW_NUMBER()`, `RANK()`, `SUM() OVER()`, and 4 views to verify KPIs, Top 10 products, monthly trends, and `$2,296,919.4883` reconciliation.
4. **Power BI Dashboard (`Sales_Performance_Dashboard.pbix`):** Connects to the 5 star-schema CSVs using 6 simple DAX measures across **Page 1 (Sales Overview)** and **Page 2 (Product Analysis)** with 3 synced slicers (`Year`, `Region`, `Category`) and drill-down hierarchies.

---

## 2. Important Screenshots to Capture

Capture and save these screenshots (for `README.md` Section 9 and your final submission):

1. **Python & Tests Screenshot:** Terminal showing `python -m pytest -v` (`10 passed`) and `validation_report.md` (`Overall Status: PASS`).
2. **Oracle SQL Developer Screenshot 1:** Schema tables under `SALES_DASHBOARD` (`DIM_DATE`, `DIM_PRODUCT`, `DIM_REGION`, `DIM_CUSTOMER`, `FACT_SALES`) + `06_validation_queries.sql` showing `PASS` for row counts, PK uniqueness, `0` orphan FKs, and `$2,296,919.4883` sales reconciliation.
3. **Oracle SQL Developer Screenshot 2:** `vw_top_10_products` output or `04_advanced_queries.sql` window-function output (`RANK()`, `SUM() OVER()`).
4. **Power BI Screenshot 1 (`Page 1: Sales Overview`):** Unfiltered view showing all 6 KPI cards (`$2,296,919.49` Total Sales), Monthly Sales Trend, Regional Sales, Category Donut/Bar, and 3 slicers.
5. **Power BI Screenshot 2 (`Page 2: Product Analysis`):** Showing Top 10 Products by Sales, Product-wise Profit Analysis, and Category/Sub-Category drill-down (`Furniture` → `Tables` loss).
6. **Power BI Screenshot 3 (`Region Slicer Test`):** Page 1 filtered by `Region = West` showing `Total Sales = $725,457.82`.

---

## 3. Presentation Walkthrough Script

### Introduction (0:00 – 0:25)
- **On Screen:** `README.md` or project folder structure.
- **Say:**
  > "Hello, I am presenting the **Sales Performance Dashboard** project in the Retail and E-commerce domain. I cleaned Kaggle's Sample Superstore dataset in Python, modeled it as a star schema in Oracle SQL, and built a two-page interactive Power BI dashboard—reconciling row counts and total sales within 0.1% across all three tools."

### Python Cleaning & Testing (0:25 – 1:05)
- **On Screen:** `notebooks/sales_analysis.ipynb` and `data/reports/validation_report.md`.
- **Say:**
  > "Starting from the untouched raw CSV (**9,994 rows**, **$2,297,200.86** sales), Python inspected for nulls, duplicates, invalid dates, and negative values. There were **0 nulls**, **0 negative sales**, **449 postal codes** missing leading zeros, and **1 exact duplicate record** (`Row ID 3407`). Removing that single duplicate left **9,993 rows** and **$2,296,919.49** sales—a **0.0122% difference**, well below 0.1%. All 10 automated pytest cases pass."

### Oracle SQL Star Schema & Queries (1:05 – 1:40)
- **On Screen:** `docs/er_diagram.md` and SQL Developer results (`03_sales_analysis.sql`, `04_advanced_queries.sql`, `06_validation_queries.sql`).
- **Say:**
  > "In Oracle 21c XE under the `SALES_DASHBOARD` schema, I built a star schema with `FACT_SALES` and four dimension tables. Using `INNER JOIN`, `GROUP BY`, `HAVING`, reusable views, and window functions (`RANK()`, `ROW_NUMBER()`, and `SUM() OVER()`), I verified the Top 10 products, 48 monthly totals, and reconciled all 9,993 rows and $2,296,919.49 in sales."

### Power BI Two-Page Interactive Demo (1:40 – 2:20)
- **On Screen:** `Sales_Performance_Dashboard.pbix`.
- **Say:**
  > "In Power BI, **Page 1 (Sales Overview)** displays 6 KPI cards (**$2,296,919.49 Total Sales**, **5,009 Orders**, **37,871 Units**, **$458.56 Average Order Value**, **$286,409.08 Profit**, and **1,894 Unique Products**), along with Monthly Sales Trend, Regional Sales, and Category Sales."
  > *(Click `West` on the Region slicer)* "Selecting **West** on the Region slicer updates all cards and charts dynamically to **$725,457.82**."
  > *(Switch to **Page 2: Product Analysis** and drill down on `Furniture`)* "On Page 2, we see the Top 10 Products led by the Canon imageCLASS 2200 Copier (**$61,599.82**), product-wise profit, and drilling into Furniture reveals that **Tables** lost **-$17,725**, while Technology and Office Supplies generate healthy margins."

### Conclusion (2:20 – 2:35)
- **Say:**
  > "Overall, revenue grew 51.5% from 2014 to 2017 with strong Q4 seasonality, `West` and `Technology` lead sales, while `Tables` and the `Central` region's low profit margin need management review. Thank you!"
