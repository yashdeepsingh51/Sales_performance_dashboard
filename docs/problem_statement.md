# Problem Statement

**Project Title:** Sales Performance Dashboard  
**Domain:** Retail and E-commerce  

---

## 1. Business Context

Retail and e-commerce organizations process thousands of order line items across multiple regions, customer segments, shipping modes, and product categories. When transaction data resides only in raw CSV extracts, leadership lacks visibility into:

- Whether overall revenue is growing or slowing down across months and years.
- Which regions, categories, and individual products drive revenue versus which ones generate losses due to heavy discounting or fulfillment costs.
- How order volume and Average Order Value (AOV) evolve over time.

## 2. Core Problem

Without a standardized cleaning pipeline, relational database warehouse, and interactive BI layer, analysts rely on ad-hoc spreadsheets that suffer from duplicate records, inconsistent date/postal-code formatting, and mismatched KPI definitions across teams.

Specifically, analyzing the Superstore retail dataset (`9,994` raw transaction lines from `2014-01-03` to `2017-12-30`) reveals subtle data and business challenges that require structured analytics:

1. **Data Integrity Risks:** An exact duplicate line item (`Row ID 3407`), `cp1252` character encoding, stripped leading zeros on `449` US postal codes, and non-unique `Product ID` to `Product Name` mappings (`32` Product IDs map to multiple product names).
2. **Hidden Profitability Leaks:** Several high-revenue sub-categories (such as `Tables` with `$206,965.53` in sales) actually lose money (`-$17,725.48` profit), and regions like `Central` lag sharply in profit margin (`7.92%` vs. `14.94%` in `West`).

## 3. Solution Objective

Build an end-to-end, reconciled analytics solution combining **Python (Pandas)**, **Oracle SQL (Star Schema)**, and **Microsoft Power BI** to answer nine core business questions accurately—while guaranteeing that total sales across raw CSV, cleaned CSV, Oracle SQL, and Power BI agree within `0.1%`.
