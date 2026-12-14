# Sales Performance Dashboard (Retail & E-commerce)

**HCL Data Analyst Training Project**  
**Tech Stack:** Python (Pandas, Matplotlib, Seaborn, Pytest) | Oracle SQL (21c XE / SQL Developer) | Microsoft Power BI

---

## 1. Project Overview

An end-to-end retail sales analytics solution built on the Kaggle **Sample Superstore** dataset. Raw retail order lines are cleaned reproducibly in Python, modeled into a star schema in Oracle SQL, and visualized in a two-page interactive Power BI dashboard (`Sales_Performance_Dashboard.pbix`)—with row counts and total sales reconciled within **0.1%**.

---

## 2. Problem Statement & Objectives

Retail transaction extracts often hide duplicate rows, formatting bugs (such as stripped ZIP leading zeros), and unprofitable products masked by high gross revenue. This project solves that by delivering:

1. Reproducible Python cleaning with audit logs (preserving raw data and legitimate loss-making orders).
2. A clean Oracle SQL star schema (`FACT_SALES` + 4 dimension tables) with joins, aggregations, window functions, and views.
3. A two-page Power BI dashboard with 6 KPIs, 3 synced slicers, and drill-down hierarchies.
4. Verified data reconciliation across Python, Oracle SQL, and Power BI within `0.1%`.

---

## 3. Dataset Description

- **Source:** Kaggle Sample Superstore CSV (`data/raw/Sample - Superstore.csv`, kept completely unmodified).
- **Raw Size:** `9,994` rows × `21` columns (`Order Date` range: `2014-01-03` to `2017-12-30`; file encoding: `cp1252`).
- **Cleaned Size:** `9,993` rows (`1` confirmed exact duplicate removed: `Row ID 3407`), exported in UTF-8 along with 5 star-schema CSVs in `data/processed/`.

---

## 4. Tools & Technologies

- **Python 3.13:** `pandas`, `numpy`, `matplotlib`, `seaborn`, `pytest`, `nbformat`
- **Oracle SQL (Oracle 21c XE & SQL Developer):** Star-schema DDL, `INNER JOIN`, `GROUP BY`, `HAVING`, `ROW_NUMBER()`, `RANK()`, `SUM() OVER()`, reusable views, and reconciliation SQL
- **Microsoft Power BI Desktop:** 1-to-Many star-schema model, 6 simple DAX measures, 2-page report (`Sales_Performance_Dashboard.pbix`)

---

## 5. Project Folder Structure

```text
Sales-Performance-Dashboard/
├── data/
│   ├── raw/                        # Untouched Sample - Superstore.csv (9,994 rows)
│   ├── processed/                  # cleaned_superstore_sales.csv + 5 star-schema CSVs
│   └── reports/
│       ├── charts/                 # 5 Python EDA charts (PNG)
│       └── screenshots/            # 6 Pytest, Oracle SQL, and Power BI screenshots
├── notebooks/
│   └── sales_analysis.ipynb        # Executed notebook with inspection, cleaning, EDA & charts
├── src/
│   ├── data_loader.py              # Read-only CSV loader & structural inspection
│   ├── data_cleaning.py            # Cleaning, feature engineering & star-schema CSV export
│   ├── data_validation.py          # Cross-layer reconciliation & quality report generator
│   └── sales_analysis.py           # EDA metrics, charts & full pipeline runner
├── sql/
│   ├── 01_create_tables.sql        # Star-schema DDL + FK indexes (Oracle 11g & 12c+)
│   ├── 02_load_data.sql            # SQL Developer import guide & post-load checks
│   ├── 03_sales_analysis.sql       # 6 core analytical queries (KPIs, trends, Top 10)
│   ├── 04_advanced_queries.sql     # HAVING, ROW_NUMBER(), RANK(), SUM() OVER()
│   ├── 05_create_views.sql         # 4 reusable reporting views
│   └── 06_validation_queries.sql   # Row count, PK, FK & sales reconciliation SQL
├── powerbi/
│   ├── data_model.md               # 4 active 1:* relationships & drill-down hierarchies
│   ├── dax_measures.md             # 6 beginner-friendly DAX measures
│   └── dashboard_design.md         # 2-page layout & step-by-step PBIX build guide
├── docs/
│   ├── problem_statement.md
│   ├── kpi_definitions.md
│   ├── er_diagram.md
│   ├── data_quality_report.md
│   ├── insights_summary.md
│   └── demo_script.md              # Presentation script & workflow walkthrough
├── tests/
│   └── test_data_validation.py     # 10 automated pytest validation tests
├── Sales_Performance_Dashboard.pbix
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 6. Python Workflow

1. **Inspect & Clean (`src/data_loader.py`, `src/data_cleaning.py`):**
   - Reads raw CSV in `cp1252` without altering it.
   - Standardizes column names, trims whitespace, parses dates (`YYYY-MM-DD`), zero-pads `449` US postal codes to 5 digits, removes `1` confirmed duplicate (`Row ID 3407`), and flags (without deleting) `1,870` legitimate negative-profit orders.
   - Exports `cleaned_superstore_sales.csv` and star-schema CSVs (`dim_date.csv`, `dim_product.csv`, `dim_region.csv`, `dim_customer.csv`, `fact_sales.csv`).
2. **Analyze & Validate (`src/sales_analysis.py`, `src/data_validation.py`):**
   - Computes KPIs, monthly/yearly/regional/category/Top 10 summaries, generates 5 PNG charts in `data/reports/charts/`, and writes `validation_report.md` and `eda_kpis.json` (strict RFC 8259 JSON).
   - Verified via `notebooks/sales_analysis.ipynb` (all 6 code cells executed with saved outputs) and `tests/test_data_validation.py` (`10/10` passing).

---

## 7. Oracle SQL Workflow

1. Connected to local Oracle 21c XE pluggable database (`localhost:1521/XEPDB1`) using the dedicated `SALES_DASHBOARD` schema.
2. Ran [01_create_tables.sql](sql/01_create_tables.sql) to create `DIM_DATE`, `DIM_PRODUCT`, `DIM_REGION`, `DIM_CUSTOMER`, and `FACT_SALES`.
3. Imported the 5 CSVs from `data/processed/` in parent-before-child order per [02_load_data.sql](sql/02_load_data.sql).
4. Executed [05_create_views.sql](sql/05_create_views.sql) (`vw_monthly_sales`, `vw_regional_sales`, `vw_product_performance`, `vw_top_10_products`), [06_validation_queries.sql](sql/06_validation_queries.sql), [03_sales_analysis.sql](sql/03_sales_analysis.sql), and [04_advanced_queries.sql](sql/04_advanced_queries.sql).

---

## 8. Power BI Dashboard Details (`Sales_Performance_Dashboard.pbix`)

Built in Microsoft Power BI Desktop using the 5 CSVs in `data/processed/` and the 6 DAX measures in [powerbi/dax_measures.md](powerbi/dax_measures.md):

- **Page 1 — Sales Overview:**
  - 6 KPI Cards (`Total Sales`, `Total Orders`, `Total Quantity`, `Average Order Value`, `Total Profit`, `Unique Products`)
  - Monthly Sales Trend (line chart)
  - Regional Sales Analysis (column chart with `region → state → city` drill-down)
  - Category-wise Sales Analysis
- **Page 2 — Product Analysis:**
  - Top 10 Products by Sales (built-in Top N filter)
  - Category & Sub-Category Analysis (`category → sub_category → product_name` drill-down)
- **Interactive Slicers:** `Year`, `Region`, `Category` (verified with `Region = West` filter test showing `$725.46K` sales and `$108.42K` profit).

---

## 9. Key KPIs (Verified Across Python, Oracle SQL & Power BI)

| KPI | Formula | Value |
|---|---|---|
| **Total Sales** | `SUM(sales)` | **`$2,296,919.49`** (`$2,296,919.4883` / `2.30M`) |
| **Total Orders** | `COUNT(DISTINCT order_id)` | **`5,009`** (`5K`) |
| **Total Quantity** | `SUM(quantity)` | **`37,871`** (`38K`) |
| **Average Order Value** | `Total Sales / Total Orders` | **`$458.56`** |
| **Total Profit** | `SUM(profit)` | **`$286,409.08`** (`286.41K`, `12.47%` margin) |
| **Unique Products** | `COUNT(DISTINCT product_key)` | **`1,894`** (`2K`, *`1,862` unique `product_id`s*) |

---

## 10. Validation & Reconciliation Results

- **Python (`pytest -v`):** **`10 / 10` tests PASSED**
- **Strict JSON & Notebook Checks:** `eda_kpis.json`, `validation_report.json`, `data_quality_report.json` **PASS**; `notebooks/sales_analysis.ipynb` all 6 code cells executed and saved.
- **Row Count & Sales Reconciliation:**
  - Raw CSV: `9,994` rows | `$2,297,200.8603`
  - Cleaned CSV & Star-Schema `fact_sales.csv`: `9,993` rows | `$2,296,919.4883` (**`0.012248%` diff vs. Raw ≤ `0.1%` — PASS**)
  - Oracle SQL (`SALES_DASHBOARD` on `XEPDB1`): `DIM_CUSTOMER = 793`, `DIM_DATE = 1,434`, `DIM_PRODUCT = 1,894`, `DIM_REGION = 632`, `FACT_SALES = 9,993` (**PASS**), `VW_TOP_10_PRODUCTS` verified.
  - Power BI (`Sales_Performance_Dashboard.pbix`): `2.30M` Total Sales, `286.41K` Total Profit, `Region = West` filter verified (`725.46K` sales, `108.42K` profit).

---

## 11. Key Business Insights

1. **Strong Multi-Year Growth with Q4 Seasonality:** Annual sales grew `51.50%` from 2014 (`$483,966.13`) to 2017 (`$733,215.26`), peaking in `2017-11` (`$118,447.83`).
2. **Regional Performance:** `West` leads sales (`$725,457.82`, `31.58%` share, `14.94%` margin); `Central` has the weakest margin (`7.92%`), and `South` has the lowest total revenue (`$391,721.91`, `17.05%`).
3. **Category Revenue vs. Profit Gap:** `Technology` leads sales (`$836,154.03`, `36.40%`, `17.40%` margin), whereas `Furniture` (`$741,718.42` sales) earns only a `2.49%` margin because `Tables` (`-$17,725.48`) and `Bookcases` (`-$3,472.56`) lose money.
4. **Top Product:** `Canon imageCLASS 2200 Advanced Copier` ranks #1 in sales (`$61,599.82`) and profit (`$25,199.93`), while 3 of the Top 10 revenue products show negative net profit.

---

## 12. Screenshots & Visual Proof

### Python Validation Tests
![Pytest Validation Results](data/reports/screenshots/01_pytest_validation.png)

### Oracle SQL Developer Validation & Top 10 View
![Oracle Validation Queries](data/reports/screenshots/02_oracle_validation.png)

![Oracle Top 10 Products View](data/reports/screenshots/03_oracle_top10.png)

### Power BI Dashboard (`Sales_Performance_Dashboard.pbix`)
![Power BI Page 1 - Sales Overview](data/reports/screenshots/04_pbi_page1_overview.png)

![Power BI Page 2 - Product Analysis](data/reports/screenshots/05_pbi_page2_product_analysis.png)

![Power BI Region Slicer Test - West](data/reports/screenshots/06_pbi_west_filter.png)

---

## 13. Instructions to Run the Project

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Run the full Python cleaning, EDA, chart & reconciliation pipeline
python -m src.sales_analysis

# 3. Run automated validation tests
python -m pytest -v
```

- **Oracle SQL:** Run scripts in `sql/` in order (`01` → CSV import per `02` → `05` → `06` → `03` → `04`) inside Oracle SQL Developer under `SALES_DASHBOARD`.
- **Power BI:** Open [Sales_Performance_Dashboard.pbix](Sales_Performance_Dashboard.pbix) in Microsoft Power BI Desktop (or follow [powerbi/data_model.md](powerbi/data_model.md), [powerbi/dax_measures.md](powerbi/dax_measures.md), and [powerbi/dashboard_design.md](powerbi/dashboard_design.md)).
