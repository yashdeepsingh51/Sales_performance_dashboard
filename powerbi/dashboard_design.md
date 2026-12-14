# Power BI Dashboard Design & Build Guide

**Project:** Sales Performance Dashboard  
**Output File:** `Sales_Performance_Dashboard.pbix` (created manually in Microsoft Power BI Desktop)

---

## 1. Required Dashboard Elements

- **6 KPI Cards (`>= 5` required):**
  1. `Total Sales` (`$2,296,919.49`)
  2. `Total Orders` (`5,009`)
  3. `Total Quantity` (`37,871`)
  4. `Average Order Value` (`$458.56`)
  5. `Total Profit` (`$286,409.08`)
  6. `Unique Products` (`1,894`)
- **3 Interactive Slicers (Synced across both pages):**
  1. `Year` (`dim_date[year]`)
  2. `Region` (`dim_region[region]`)
  3. `Category` (`dim_product[category]`)
- **Built-in Drill-Down Hierarchies:**
  - `Order Date Hierarchy`: `year` → `quarter_label` → `month_abbr`
  - `Product Hierarchy`: `category` → `sub_category` → `product_name`
  - `Region Hierarchy`: `region` → `state` → `city`

---

## 2. Two-Page Dashboard Layout

### Page 1: Sales Overview
- **Top Slicer Bar (3 Synced Slicers):** `Year`, `Region`, `Category`
- **Top KPI Row (6 KPI Cards):** `Total Sales`, `Total Orders`, `Total Quantity`, `Average Order Value`, `Total Profit`, `Unique Products`
- **Visual 1 — Monthly Sales Trend (Line Chart):**
  - **Title:** `Monthly Sales Trend (2014–2017)`
  - **X-axis:** `dim_date[year_month]` (sorted by `date_key`) or **Order Date Hierarchy** (drill-down enabled)
  - **Y-axis:** `[Total Sales]` (optional tooltip: `[Total Profit]`, `[Total Orders]`)
- **Visual 2 — Regional Sales Analysis (Clustered Column Chart):**
  - **Title:** `Sales & Profit by Region`
  - **X-axis:** **Region Hierarchy** (`region → state → city` for drill-down)
  - **Y-axis:** `[Total Sales]` (add `[Total Profit]` and `[Total Orders]` to **Tooltips**)
- **Visual 3 — Category-wise Sales Analysis (Donut or Clustered Bar Chart):**
  - **Title:** `Sales Share by Category`
  - **Legend / Y-axis:** `dim_product[category]`
  - **Values / X-axis:** `[Total Sales]` (Detail labels: Category, Value, `% of Total`)

### Page 2: Product Analysis
- **Top Slicer Bar:** Synced `Year`, `Region`, `Category` slicers (**View → Sync slicers**)
- **Visual 1 — Top 10 Products by Sales (Horizontal Clustered Bar Chart):**
  - **Title:** `Top 10 Products by Total Sales`
  - **Y-axis:** `dim_product[product_name]`
  - **X-axis:** `[Total Sales]`
  - **Built-in Top N Filter:** Filters pane → `product_name` → **Filter type: Top N** → Show items: **Top 10** by `[Total Sales]`
- **Visual 2 — Product-wise Profit Analysis (Clustered Bar Chart or Matrix Table):**
  - **Title:** `Product-wise Sales vs. Profit`
  - **Y-axis / Rows:** `dim_product[product_name]` (sorted by `[Total Profit]` ascending or descending; also great as a searchable Table/Matrix showing `[Total Sales]`, `[Total Profit]`, `[Total Quantity]`, `[Total Orders]`)
  - **Conditional Formatting (Optional):** Highlight negative `[Total Profit]` in red so loss-making products stand out immediately.
- **Visual 3 — Category and Sub-Category Analysis (Clustered Bar Chart with Drill-Down):**
  - **Title:** `Category & Sub-Category Sales and Profit`
  - **Y-axis:** **Product Hierarchy** (`category → sub_category → product_name`)
  - **X-axis:** `[Total Sales]` and `[Total Profit]` (or `[Total Sales]` on X-axis and `[Total Profit]` in Tooltips)
  - **Drill-Down Note:** Turning on Drill Mode lets you click `Furniture` to reveal `Chairs` (`+$26,602` profit) vs. `Tables` (`-$17,725` loss) and `Bookcases` (`-$3,473` loss).

---

## 3. Formatting Standards

- **Canvas:** 16:9 (`1280 × 720 px`), clean light background (`#F5F7FA`), white cards (`#FFFFFF`) with subtle borders.
- **Palette:** Primary Navy `#1B365D`, Accent Teal `#2A9D8F`, Alert Coral `#E63946` (losses).
- **Number Formats:** Currency `$#,##0.00` (cards) / `$#,##0` (axis); Counts `#,##0`.

---

## 4. Exact Manual Build & Verification Steps (Power BI Desktop)

1. Open **Microsoft Power BI Desktop** (Windows).
2. Click **Get Data → Text/CSV** and import `dim_date.csv`, `dim_product.csv`, `dim_region.csv`, `dim_customer.csv`, and `fact_sales.csv` from `data/processed/`.
3. Open **Transform Data** (Power Query): confirm `dim_region[postal_code]` is **Text**, `dim_date[full_date]` is **Date**, and `sales`/`profit` are **Decimal Number**, then click **Close & Apply**.
4. In **Model View**, verify the 4 active `1:*` relationships per [data_model.md](data_model.md) (`dim_date`, `dim_product`, `dim_region`, `dim_customer` → `fact_sales`).
5. Set **Sort by Column**: `dim_date[month_abbr]` by `month_num`, and `dim_date[year_month]` by `date_key`.
6. Create the 3 drill-down hierarchies (`Order Date Hierarchy`, `Product Hierarchy`, `Region Hierarchy`).
7. Create the 6 DAX measures from [dax_measures.md](dax_measures.md).
8. Build **Page 1: Sales Overview** and **Page 2: Product Analysis** with the 3 synced slicers.
9. **Reconcile & Test Inside Power BI:**
   - Unfiltered KPIs match Python & SQL: `Total Sales = $2,296,919.49` (`0.012248%` ≤ `0.1%` vs. raw CSV `$2,297,200.86`), `Total Orders = 5,009`, `Total Quantity = 37,871`, `AOV = $458.56`, `Total Profit = $286,409.08`, `Unique Products = 1,894`.
   - **Region Slicer Test:** Select `West` → `Total Sales` must update to `$725,457.82` (`1,611` orders, `$108,418.45` profit). Clear slicer and select `South` → `$391,721.91` (`822` orders).
   - **Drill-Down Test:** Click **Drill Down** on Category & Sub-Category chart (`Furniture` → `Tables`, `Chairs`, `Bookcases`, `Furnishings`) and on Region chart (`West` → States → Cities).
10. Save the file in the repository root as **`Sales_Performance_Dashboard.pbix`** and capture screenshots of both pages for `README.md`.
