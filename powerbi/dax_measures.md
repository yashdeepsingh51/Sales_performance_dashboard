# Power BI DAX Measures (6 Simple Measures)

**Project:** Sales Performance Dashboard

These six beginner-friendly DAX measures cover every KPI required by the HCL project specification and match your Python and Oracle SQL totals exactly.

---

## 1. Total Sales
```dax
Total Sales = SUM(fact_sales[sales])
```
- **Format:** Currency (`$#,##0.00`)
- **Expected Unfiltered Value:** `$2,296,919.49`
- **Meaning:** Adds up total sales revenue across all matching rows.

## 2. Total Orders
```dax
Total Orders = DISTINCTCOUNT(fact_sales[order_id])
```
- **Format:** Whole Number (`#,##0`)
- **Expected Unfiltered Value:** `5,009`
- **Meaning:** Counts unique orders (because one order can contain multiple line items).

## 3. Total Quantity
```dax
Total Quantity = SUM(fact_sales[quantity])
```
- **Format:** Whole Number (`#,##0`)
- **Expected Unfiltered Value:** `37,871`
- **Meaning:** Adds up total units sold.

## 4. Average Order Value (AOV)
```dax
Average Order Value = DIVIDE([Total Sales], [Total Orders], 0)
```
- **Format:** Currency (`$#,##0.00`)
- **Expected Unfiltered Value:** `$458.56`
- **Meaning:** Divides total sales by unique orders (`DIVIDE` safely avoids divide-by-zero errors).

## 5. Total Profit
```dax
Total Profit = SUM(fact_sales[profit])
```
- **Format:** Currency (`$#,##0.00`)
- **Expected Unfiltered Value:** `$286,409.08`
- **Meaning:** Adds up net profit (including legitimate negative-profit discounted orders).

## 6. Unique Products
```dax
Unique Products = DISTINCTCOUNT(fact_sales[product_key])
```
- **Format:** Whole Number (`#,##0`)
- **Expected Unfiltered Value:** `1,894`
- **Meaning:** Counts distinct product entries sold in the active filter/slicer context.

---

### Note on Top 10 Products & Monthly Trends (No Extra DAX Required)

- **Top 10 Products:** Use Power BI's built-in **Filters pane → `product_name` → Filter type: Top N → Show Top 10 by `[Total Sales]`**.
- **Monthly Trend:** Put `dim_date[year_month]` (or the **Order Date Hierarchy**) on the Line Chart X-axis and `[Total Sales]` on the Y-axis.
