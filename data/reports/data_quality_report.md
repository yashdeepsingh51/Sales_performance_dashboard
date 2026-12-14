# Data Quality Report

## Summary Counts

| Data Quality Metric | Count |
|---|---|
| Original Row Count | 9,994 |
| Cleaned Row Count | 9,993 |
| Records Removed Total | 1 |
| Exact Duplicates (All Columns) | 0 |
| Business Duplicates (Excl. `row_id`) | 1 |
| Removed Duplicate `row_id` Values | [3407] |
| Total Null Values Detected | 0 |
| Negative Sales Records | 0 |
| Zero Sales Records | 0 |
| Negative Profit Records (Loss Orders Preserved) | 1,870 |
| Invalid Order Dates | 0 |
| Invalid Ship Dates | 0 |
| Ship Date Before Order Date | 0 |
| Postal Codes Zero-Padded to 5 Digits | 449 |

## Documented Cleaning Decisions

1. Standardized all 21 column names to lowercase snake_case (e.g., 'Order Date' -> 'order_date', 'Sub-Category' -> 'sub_category').
2. Trimmed leading/trailing whitespace across 15 text columns and normalized empty strings to missing (NA).
3. Parsed order_date and ship_date to datetime64[ns] (invalid order_date=0, invalid ship_date=0, ship_date < order_date=0).
4. Converted postal_code from integer to 5-character zero-padded string to preserve US Northeast leading zeros.
5. Verified 0 missing values in critical fields (order_id, order_date, product_id, region, sales, quantity); no imputation needed.
6. Removed confirmed duplicate line item(s) identical across all 20 business columns (excluding row_id): removed row_id=[3407].
7. Investigated negative values: negative sales=0, zero sales=0, negative profit=1870. Preserved all records and added audit flags (is_return_or_refund, is_loss_order) so valid returns or discounted loss orders are never silently deleted.
8. Engineered time, order, and financial features from existing columns: order_year, order_quarter_num, order_quarter, order_month, order_month_name, order_month_abbr, order_year_month, shipping_days, profit_margin_pct, unit_price_after_discount, order_total_sales, and order_item_count.

## Records Modified Notes

- Zero-padded 449 postal_code values to 5-character strings (e.g., '1040' -> '01040').
