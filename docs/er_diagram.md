# Entity-Relationship & Star Schema Diagram

**Project:** Sales Performance Dashboard  
**Schema Design:** Classic Star Schema (`1` central Fact table + `4` Dimension tables) implemented identically in Oracle SQL (`sql/01_create_tables.sql`) and Power BI (`powerbi/data_model.md`).

---

## 1. Star Schema Diagram

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_SALES : "order_date_key (active)"
    DIM_DATE ||--o{ FACT_SALES : "ship_date_key (role-playing)"
    DIM_PRODUCT ||--o{ FACT_SALES : "product_key"
    DIM_REGION ||--o{ FACT_SALES : "region_key"
    DIM_CUSTOMER ||--o{ FACT_SALES : "customer_key"

    DIM_DATE {
        NUMBER date_key PK "YYYYMMDD"
        DATE full_date UK
        NUMBER year
        NUMBER quarter_num
        VARCHAR2 quarter_label
        NUMBER month_num
        VARCHAR2 month_name
        VARCHAR2 month_abbr
        VARCHAR2 year_month
    }

    DIM_PRODUCT {
        NUMBER product_key PK "Surrogate key (1..1894)"
        VARCHAR2 product_id
        VARCHAR2 category
        VARCHAR2 sub_category
        VARCHAR2 product_name
    }

    DIM_REGION {
        NUMBER region_key PK "Surrogate key (1..632)"
        VARCHAR2 region
        VARCHAR2 country
        VARCHAR2 state
        VARCHAR2 city
        VARCHAR2 postal_code "5-char zero-padded"
    }

    DIM_CUSTOMER {
        NUMBER customer_key PK "Surrogate key (1..793)"
        VARCHAR2 customer_id
        VARCHAR2 customer_name
        VARCHAR2 segment
    }

    FACT_SALES {
        NUMBER sales_id PK
        NUMBER row_id UK
        VARCHAR2 order_id
        NUMBER order_date_key FK
        NUMBER ship_date_key FK
        NUMBER product_key FK
        NUMBER region_key FK
        NUMBER customer_key FK
        VARCHAR2 ship_mode
        NUMBER sales
        NUMBER quantity
        NUMBER discount
        NUMBER profit
        NUMBER shipping_days
        NUMBER profit_margin_pct
    }
```

---

## 2. Table & Design Rationale

| Table | Row Count | Primary Key | Key Design Decisions |
|---|---|---|---|
| `FACT_SALES` | `9,993` | `sales_id` | Grain is one order line item (`row_id`). Stores additive numeric measures (`sales`, `quantity`, `profit`) and degenerate dimension attributes (`order_id`, `ship_mode`). |
| `DIM_DATE` | `1,434` | `date_key` | Covers every unique `order_date` and `ship_date` from `2014-01-03` to `2018-01-05` so both `order_date_key` and `ship_date_key` foreign keys resolve cleanly. |
| `DIM_PRODUCT` | `1,894` | `product_key` | Uses a surrogate key because raw data inspection proved `32` `product_id` values map to more than one `product_name` (and `16` names map to multiple IDs). |
| `DIM_REGION` | `632` | `region_key` | Captures unique `(region, country, state, city, postal_code)` combinations. `postal_code` is stored as `VARCHAR2(10)` / Text to preserve leading zeros. |
| `DIM_CUSTOMER` | `793` | `customer_key` | Captures unique `(customer_id, customer_name, segment)` records cleanly linked via `customer_key`. |
