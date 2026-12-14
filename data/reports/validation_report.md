# Stage 1 Validation & Reconciliation Report

**Overall Status:** `PASS`

## Reconciliation Metrics

| Metric | Value |
|---|---|
| Original Raw CSV Row Count | 9,994 |
| Cleaned CSV Row Count | 9,993 |
| Oracle `fact_sales` CSV Row Count | 9,993 |
| Raw CSV Total Sales | $2,297,200.8603 |
| Cleaned CSV Total Sales | $2,296,919.4883 |
| Oracle `fact_sales` CSV Total Sales | $2,296,919.4883 |
| Raw vs Cleaned Difference (%) | 0.012248% (Limit: <= 0.1%) |
| Cleaned vs Fact_Sales Difference (%) | 0.000000% (Limit: <= 0.1%) |

## Check Results

| Check | Expected | Actual | Status |
|---|---|---|---|
| Row Count Reconciliation (Raw - Removed = Cleaned = Fact) | 9993 (raw=9994, removed=1) | cleaned=9993, fact_sales=9993 | **PASS** |
| Total Sales Reconciliation (Raw CSV vs Cleaned CSV <= 0.1%) | <= 0.1% diff from 2,297,200.8603 | 2,296,919.4883 (diff=0.012248%) | **PASS** |
| Total Sales Reconciliation (Cleaned CSV vs Fact_Sales CSV <= 0.1%) | <= 0.1% diff from 2,296,919.4883 | 2,296,919.4883 (diff=0.000000%) | **PASS** |
| Critical Columns Non-Null Check | 0 nulls | 0 nulls | **PASS** |
| Zero Remaining Duplicate Business Records | 0 duplicates | 0 duplicates | **PASS** |
| Date Standardization & Chronological Order Check | 0 invalid dates, 0 ship_date < order_date | invalid=0, ship_before_order=0 | **PASS** |
| Star Schema Foreign Key Referential Integrity | 0 orphan foreign keys | 0 orphan foreign keys | **PASS** |
| Top 10 Products Reconciliation (Cleaned vs Star Schema) | Identical Top 10 product ranking and sales | Exact match | **PASS** |
| Monthly Sales Reconciliation (Cleaned vs Star Schema) | Identical 48 monthly totals | Exact match | **PASS** |
