# Power BI Data Model (Simple Star Schema)

**Project:** Sales Performance Dashboard  
**Target File:** `Sales_Performance_Dashboard.pbix`  
**Source Files:** Five CSVs in `data/processed/` (imported via **Get Data → Text/CSV**)

---

## 1. Tables to Import

| Table Name | Role | Source CSV | Expected Rows |
|---|---|---|---|
| `fact_sales` | Fact Table | `data/processed/fact_sales.csv` | `9,993` |
| `dim_date` | Date Dimension | `data/processed/dim_date.csv` | `1,434` |
| `dim_product` | Product Dimension | `data/processed/dim_product.csv` | `1,894` |
| `dim_region` | Region Dimension | `data/processed/dim_region.csv` | `632` |
| `dim_customer` | Customer Dimension | `data/processed/dim_customer.csv` | `793` |

*(Optional: Create an empty `_Measures` table via **Home → Enter Data** to keep your 6 DAX measures organized together.)*

---

## 2. Important Data Type Checks (Transform Data)

Before clicking **Close & Apply**:
- In `dim_region`, verify `postal_code` is **Text** (so leading zeros like `01040` are preserved).
- In `dim_date`, verify `full_date` is **Date** (`YYYY-MM-DD`).
- In `fact_sales`, verify `sales` and `profit` are **Decimal Number** and `quantity` is **Whole Number**.

---

## 3. Simple Star-Schema Relationships (4 Active `1:*` Links)

In **Model View**, connect each dimension table to `fact_sales` using a **One-to-Many (`1:*`)**, **Single-direction** filter:

1. `dim_date[date_key]` (`1`) → `fact_sales[order_date_key]` (`*`)
2. `dim_product[product_key]` (`1`) → `fact_sales[product_key]` (`*`)
3. `dim_region[region_key]` (`1`) → `fact_sales[region_key]` (`*`)
4. `dim_customer[customer_key]` (`1`) → `fact_sales[customer_key]` (`*`)

```text
          dim_date (1) ──────┐
          dim_product (1) ───┼──▶ (*) fact_sales
          dim_region (1) ────┤
          dim_customer (1) ──┘
```

---

## 4. Chronological Month Sorting

To prevent Power BI from sorting months alphabetically (`Apr, Aug, Dec...`):
- Select `dim_date[month_abbr]` → **Column tools → Sort by column** → `month_num`.
- Select `dim_date[year_month]` → **Column tools → Sort by column** → `date_key`.

---

## 5. Built-in Drill-Down Hierarchies

Right-click the top column in the **Data** pane → **Create hierarchy**, then drag child fields underneath:

1. **Order Date Hierarchy (`dim_date`):** `year` → `quarter_label` → `month_abbr`
2. **Product Hierarchy (`dim_product`):** `category` → `sub_category` → `product_name`
3. **Region Hierarchy (`dim_region`):** `region` → `state` → `city`
