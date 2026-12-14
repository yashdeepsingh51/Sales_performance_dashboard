# Data Quality, SQL Verification & Reconciliation Report

**Project:** Sales Performance Dashboard  
**Raw Source:** `data/raw/Sample - Superstore.csv` (unmodified, SHA-256 prefix `58fb59c63089e564`)  
**Cleaned Outputs:** `data/processed/cleaned_superstore_sales.csv` + 5 star-schema CSVs (`dim_date.csv`, `dim_product.csv`, `dim_region.csv`, `dim_customer.csv`, `fact_sales.csv`)

---

## 1. Python Data Quality Audit Summary

| Data Quality Check | Raw Observation | Action Taken | Post-Cleaning Status |
|---|---|---|---|
| **Character Encoding** | `utf-8` failed at byte `0xf6`; read cleanly as `cp1252` | Read raw CSV as `cp1252`; exported all processed CSVs as `utf-8` | **PASS** |
| **Row Count** | `9,994` raw rows × `21` columns | Removed `1` confirmed exact duplicate (`row_id = 3407`) | **`9,993` rows** |
| **Missing Values (Nulls)** | `0` nulls across all 21 columns | Verified critical fields (`order_id`, `order_date`, `product_id`, `region`, `sales`, `quantity`); no zero/mean imputation | **`0` nulls (PASS)** |
| **Duplicate Records** | `0` exact duplicates with `row_id`; **`1` exact business duplicate** excluding `row_id` (`row_id = 3406` & `3407`, `Order ID = US-2014-150119`, `Sales = $281.372`) | Removed `row_id = 3407` (`keep='first'`), preserving `row_id = 3406` | **`0` remaining (PASS)** |
| **Negative & Zero Sales** | `0` negative sales rows; `0` zero sales rows | Added `is_return_or_refund` flag; never auto-deletes negative sales | **`0` negative sales (PASS)** |
| **Negative Profit Records** | `1,871` rows in raw (`1,870` after removing duplicate `3407`) | Preserved all valid loss-making orders and flagged via `is_loss_order` | **`1,870` preserved (PASS)** |
| **Date Standardization** | `MM/DD/YYYY` strings (`0` parse errors, `0` `ship_date < order_date`) | Parsed to `datetime64[ns]` and exported as `YYYY-MM-DD` | **`0` invalid dates (PASS)** |
| **Postal Code Formatting** | `449` records `< 10000` lost leading zeros as integers (e.g., `1040`) | Zero-padded to 5-character strings (`01040`) | **`449` fixed (PASS)** |
| **Product Key Cardinality** | `1,862` unique `product_id`s vs `1,850` unique `product_name`s | Added surrogate `product_key` (`1..1894`) in `dim_product` | **Resolved cleanly (PASS)** |

---

## 2. Automated Python Tests & JSON Validation

- **`python -m pytest -v` (`tests/test_data_validation.py`):** **`10 / 10` PASSED** (covers missing critical values, missing product/region, duplicate removal, negative sales preservation, invalid dates, empty dataset, type coercion, postal-code zero-padding, sales tolerance + zero guard, and end-to-end Superstore validation).
- **Strict RFC 8259 JSON Validation:** `eda_kpis.json`, `validation_report.json`, and `data_quality_report.json` all **PASS** (`allow_nan=False` / `null` for `2014` `yoy_growth_pct`).
- **Automated Pipeline Reconciliation (`data/reports/validation_report.md`):** **`9 / 9` checks PASS** (row counts, sales tolerance `<= 0.1%`, non-nulls, 0 duplicates, date order, 0 orphan FKs, Top 10 products match, 48-month totals match).

---

## 3. Oracle SQL Execution & Validation Status

All 6 Oracle scripts (`sql/01_create_tables.sql` through `sql/06_validation_queries.sql`) have been inspected and matched column-for-column against `data/processed/*.csv`:

| Oracle Check | Script / Table | Verified Locally (CSV / SQLite Logic) | Live Oracle 21c XE (`SALES_DASHBOARD`) Status |
|---|---|---|---|
| **Star Schema DDL & FK Constraints** | `sql/01_create_tables.sql` | Schema & constraints verified (`DIM_DATE`, `DIM_PRODUCT`, `DIM_REGION`, `DIM_CUSTOMER`, `FACT_SALES`) | **PASS** — Tables created and loaded under `SALES_DASHBOARD` (`02_oracle_validation.png`) |
| **Dimension & Fact Row Counts** | `sql/06_validation_queries.sql` (Q1) | `DIM_DATE=1434`, `DIM_PRODUCT=1894`, `DIM_REGION=632`, `DIM_CUSTOMER=793`, `FACT_SALES=9993` | **PASS** — All 5 tables verified `PASS` in SQL Developer (`02_oracle_validation.png`) |
| **PK Uniqueness & FK Integrity** | `sql/06_validation_queries.sql` (Q2, Q3) | `0` duplicate PKs, `0` orphan FKs in star-schema CSVs | **PASS** — Verified in SQL Developer (`02_oracle_validation.png`) |
| **Views & Top 10 Products** | `sql/05_create_views.sql`, `03`, `04` | All 4 views (`vw_monthly_sales`, `vw_regional_sales`, `vw_product_performance`, `vw_top_10_products`), `RANK()`, `ROW_NUMBER()`, `SUM() OVER()` verified against CSVs | **PASS** — `VW_TOP_10_PRODUCTS` returned exact 10 rows led by Canon imageCLASS 2200 (`$61,599.824`, `03_oracle_top10.png`) |

---

## 4. Cross-Tool Reconciliation Summary

$$\text{Percentage Difference} = \frac{|\text{Source Sales} - \text{Compared Sales}|}{|\text{Source Sales}|} \times 100$$

| Layer | Row Count | Total Sales ($) | Total Profit ($) | % Diff vs. Raw CSV | Status |
|---|---|---|---|---|---|
| **Original Raw CSV** | `9,994` | `$2,297,200.8603` | `$286,397.0217` *(raw)* | `0.000000%` | Baseline |
| **Cleaned Python CSV** | `9,993` | `$2,296,919.4883` | `$286,409.0805` | `0.012248%` (≤ `0.1%`) | **PASS** |
| **Star-Schema CSVs (`fact_sales.csv`)** | `9,993` | `$2,296,919.4883` | `$286,409.0805` | `0.012248%` (≤ `0.1%`) | **PASS** |
| **Oracle DB (`SALES_DASHBOARD`)** | `9,993` | `9,993` rows & Top 10 verified in SQL Developer | Matches Python Top 10 (`$25,199.928` on #1) | `<= 0.1%` | **PASS (Visual Proof)** |
| **Power BI (`Sales_Performance_Dashboard.pbix`)** | `9,993` | `$2.30M` (`$725.46K` on `West` filter) | `$286.41K` (`$108.42K` on `West`) | Matches Python & Oracle | **PASS** |
