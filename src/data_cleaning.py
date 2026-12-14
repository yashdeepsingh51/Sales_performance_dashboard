"""Reproducible data cleaning, feature engineering, and Oracle CSV export.

Follows strict data-preservation rules:
- Never modifies the raw input file.
- Standardizes column names and trims whitespace.
- Removes only confirmed duplicate records (identical across all business
  attributes excluding `row_id`, specifically Row ID 3407 in Superstore).
- Preserves negative sales/profit records and flags them for investigation
  instead of deleting valid returns, refunds, or discounted loss orders.
- Never imputes missing sales amounts with zero or mean.
- Records every cleaning metric and decision for the data-quality report.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

CRITICAL_NON_NULL_COLUMNS = (
    "order_id",
    "order_date",
    "product_id",
    "region",
    "sales",
    "quantity",
)


@dataclass
class CleaningReport:
    """Structured audit log of every data quality observation and action."""

    original_row_count: int = 0
    cleaned_row_count: int = 0
    exact_duplicates_detected: int = 0
    content_duplicates_detected: int = 0
    duplicate_row_ids_removed: list[int] = field(default_factory=list)
    null_values_detected: dict[str, int] = field(default_factory=dict)
    rows_dropped_missing_critical: int = 0
    negative_sales_records: int = 0
    zero_sales_records: int = 0
    negative_profit_records: int = 0
    invalid_order_dates: int = 0
    invalid_ship_dates: int = 0
    ship_before_order_count: int = 0
    postal_codes_zero_padded: int = 0
    records_removed_total: int = 0
    records_modified_notes: list[str] = field(default_factory=list)
    cleaning_decisions: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Serialize cleaning audit fields into a JSON-compatible dictionary."""
        return {
            "original_row_count": self.original_row_count,
            "cleaned_row_count": self.cleaned_row_count,
            "exact_duplicates_detected": self.exact_duplicates_detected,
            "content_duplicates_detected": self.content_duplicates_detected,
            "duplicate_row_ids_removed": self.duplicate_row_ids_removed,
            "null_values_detected": self.null_values_detected,
            "rows_dropped_missing_critical": self.rows_dropped_missing_critical,
            "negative_sales_records": self.negative_sales_records,
            "zero_sales_records": self.zero_sales_records,
            "negative_profit_records": self.negative_profit_records,
            "invalid_order_dates": self.invalid_order_dates,
            "invalid_ship_dates": self.invalid_ship_dates,
            "ship_before_order_count": self.ship_before_order_count,
            "postal_codes_zero_padded": self.postal_codes_zero_padded,
            "records_removed_total": self.records_removed_total,
            "records_modified_notes": self.records_modified_notes,
            "cleaning_decisions": self.cleaning_decisions,
        }


def standardize_column_name(name: str) -> str:
    """Convert a column header into lowercase snake_case."""
    cleaned = name.strip().lower()
    cleaned = re.sub(r"[^a-z0-9]+", "_", cleaned)
    return cleaned.strip("_")


def _parse_dates_safely(series: pd.Series) -> pd.Series:
    """Parse date strings consistently using MM/DD/YYYY first, then fallback."""
    if pd.api.types.is_datetime64_any_dtype(series):
        return series

    as_str = series.astype("string").str.strip()
    parsed = pd.to_datetime(as_str, format="%m/%d/%Y", errors="coerce")

    # Fallback only for values that did not match MM/DD/YYYY (e.g., ISO YYYY-MM-DD)
    needs_fallback = parsed.isna() & as_str.notna() & (as_str != "")
    if needs_fallback.any():
        fallback = pd.to_datetime(as_str[needs_fallback], errors="coerce")
        parsed = parsed.where(~needs_fallback, fallback)

    return parsed


def _format_postal_code(series: pd.Series) -> tuple[pd.Series, int]:
    """Normalize US postal codes to 5-character zero-padded strings."""
    cleaned = (
        series.astype("string")
        .str.strip()
        .str.replace(r"\.0$", "", regex=True)
    )
    valid_digits = cleaned.str.fullmatch(r"\d{1,5}")
    short_codes = int((valid_digits.fillna(False) & (cleaned.str.len() < 5)).sum())
    padded = cleaned.where(~valid_digits.fillna(False), cleaned.str.zfill(5))
    return padded, short_codes


def clean_sales_data(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, CleaningReport]:
    """Clean the Superstore retail dataset and engineer analytical features.

    Args:
        raw_df: Unmodified raw DataFrame loaded from CSV.

    Returns:
        Tuple of (cleaned DataFrame with derived features, CleaningReport).
    """
    report = CleaningReport(original_row_count=int(len(raw_df)))
    if raw_df.empty:
        report.cleaning_decisions.append(
            "Input dataset is empty; no rows processed."
        )
        return raw_df.copy(), report

    df = raw_df.copy()

    # 1. Column name standardization
    df.columns = [standardize_column_name(col) for col in df.columns]
    report.cleaning_decisions.append(
        "Standardized all 21 column names to lowercase snake_case "
        "(e.g., 'Order Date' -> 'order_date', 'Sub-Category' -> 'sub_category')."
    )

    # 2. Trim leading/trailing whitespace on string columns
    obj_cols = df.select_dtypes(include=["object", "string"]).columns.tolist()
    for col in obj_cols:
        # Convert empty/whitespace-only strings to NA so missing values are explicit
        stripped = df[col].astype("string").str.strip()
        df[col] = stripped.replace("", pd.NA)
    report.cleaning_decisions.append(
        f"Trimmed leading/trailing whitespace across {len(obj_cols)} text columns "
        "and normalized empty strings to missing (NA)."
    )

    # 3. Record null values before treatment
    report.null_values_detected = {
        col: int(cnt) for col, cnt in df.isnull().sum().items()
    }

    # 4. Numeric data type correction (preserving NaN on unparseable values)
    for col in ("sales", "discount", "profit"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").astype("float64")
    if "quantity" in df.columns:
        df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    if "row_id" in df.columns:
        df["row_id"] = pd.to_numeric(df["row_id"], errors="coerce")

    # 5. Date format standardization & invalid date validation
    if "order_date" in df.columns:
        df["order_date"] = _parse_dates_safely(df["order_date"])
        report.invalid_order_dates = int(df["order_date"].isna().sum())
    if "ship_date" in df.columns:
        df["ship_date"] = _parse_dates_safely(df["ship_date"])
        report.invalid_ship_dates = int(df["ship_date"].isna().sum())

    if "order_date" in df.columns and "ship_date" in df.columns:
        valid_both = df["order_date"].notna() & df["ship_date"].notna()
        report.ship_before_order_count = int(
            (df.loc[valid_both, "ship_date"] < df.loc[valid_both, "order_date"]).sum()
        )
    report.cleaning_decisions.append(
        f"Parsed order_date and ship_date to datetime64[ns] "
        f"(invalid order_date={report.invalid_order_dates}, "
        f"invalid ship_date={report.invalid_ship_dates}, "
        f"ship_date < order_date={report.ship_before_order_count})."
    )

    # 6. Postal code zero-padding (preserve leading zeros lost by integer import)
    if "postal_code" in df.columns:
        df["postal_code"], report.postal_codes_zero_padded = _format_postal_code(
            df["postal_code"]
        )
        report.records_modified_notes.append(
            f"Zero-padded {report.postal_codes_zero_padded} postal_code values "
            "to 5-character strings (e.g., '1040' -> '01040')."
        )
        report.cleaning_decisions.append(
            "Converted postal_code from integer to 5-character zero-padded string "
            "to preserve US Northeast leading zeros."
        )

    # 7. Missing critical value handling (never impute sales with 0 or mean)
    critical_present = [c for c in CRITICAL_NON_NULL_COLUMNS if c in df.columns]
    missing_critical_mask = df[critical_present].isna().any(axis=1)
    if "order_date" in df.columns:
        missing_critical_mask = missing_critical_mask | df["order_date"].isna()
    report.rows_dropped_missing_critical = int(missing_critical_mask.sum())
    if report.rows_dropped_missing_critical > 0:
        df = df.loc[~missing_critical_mask].copy()
        report.cleaning_decisions.append(
            f"Dropped {report.rows_dropped_missing_critical} rows with missing "
            "critical fields or unparseable order_date (sales never imputed)."
        )
    else:
        report.cleaning_decisions.append(
            "Verified 0 missing values in critical fields "
            "(order_id, order_date, product_id, region, sales, quantity); "
            "no imputation needed."
        )

    # Ensure integer types on clean non-null integer columns
    for int_col in ("row_id", "quantity"):
        if int_col in df.columns and df[int_col].notna().all():
            df[int_col] = df[int_col].astype("int64")

    # 8. Duplicate detection & removal (only confirmed duplicates across business columns)
    report.exact_duplicates_detected = int(df.duplicated().sum())
    business_cols = [c for c in df.columns if c != "row_id"]
    dup_mask = df.duplicated(subset=business_cols, keep="first")
    report.content_duplicates_detected = int(dup_mask.sum())
    if report.content_duplicates_detected > 0:
        if "row_id" in df.columns:
            report.duplicate_row_ids_removed = (
                df.loc[dup_mask, "row_id"].astype(int).tolist()
            )
        df = df.loc[~dup_mask].copy()
        report.cleaning_decisions.append(
            "Removed confirmed duplicate line item(s) identical across all 20 "
            f"business columns (excluding row_id): removed row_id="
            f"{report.duplicate_row_ids_removed}."
        )
    else:
        report.cleaning_decisions.append("No duplicate business records detected.")

    # 9. Negative sales & negative profit investigation (preserve valid returns/losses)
    if "sales" in df.columns:
        report.negative_sales_records = int((df["sales"] < 0).sum())
        report.zero_sales_records = int((df["sales"] == 0).sum())
        df["is_return_or_refund"] = df["sales"] < 0
    if "profit" in df.columns:
        report.negative_profit_records = int((df["profit"] < 0).sum())
        df["is_loss_order"] = df["profit"] < 0
    report.cleaning_decisions.append(
        f"Investigated negative values: negative sales={report.negative_sales_records}, "
        f"zero sales={report.zero_sales_records}, negative profit={report.negative_profit_records}. "
        "Preserved all records and added audit flags (is_return_or_refund, is_loss_order) "
        "so valid returns or discounted loss orders are never silently deleted."
    )

    # 10. Feature engineering (strictly derived from existing columns)
    df = add_analytical_features(df)
    report.cleaning_decisions.append(
        "Engineered time, order, and financial features from existing columns: "
        "order_year, order_quarter_num, order_quarter, order_month, "
        "order_month_name, order_month_abbr, order_year_month, shipping_days, "
        "profit_margin_pct, unit_price_after_discount, order_total_sales, "
        "and order_item_count."
    )

    df = df.reset_index(drop=True)
    report.cleaned_row_count = int(len(df))
    report.records_removed_total = report.original_row_count - report.cleaned_row_count
    return df, report


def add_analytical_features(df: pd.DataFrame) -> pd.DataFrame:
    """Derive calendar, shipping, and order-level analytical columns."""
    out = df.copy()

    if "order_date" in out.columns:
        out["order_year"] = out["order_date"].dt.year.astype("int64")
        out["order_month"] = out["order_date"].dt.month.astype("int64")
        out["order_month_name"] = out["order_date"].dt.month_name()
        out["order_month_abbr"] = out["order_date"].dt.strftime("%b")
        out["order_quarter_num"] = out["order_date"].dt.quarter.astype("int64")
        out["order_quarter"] = "Q" + out["order_quarter_num"].astype(str)
        out["order_year_month"] = out["order_date"].dt.strftime("%Y-%m")

    if "order_date" in out.columns and "ship_date" in out.columns:
        out["shipping_days"] = (out["ship_date"] - out["order_date"]).dt.days

    if "profit" in out.columns and "sales" in out.columns:
        out["profit_margin_pct"] = np.where(
            out["sales"] != 0,
            np.round((out["profit"] / out["sales"]) * 100.0, 4),
            np.nan,
        )

    if "sales" in out.columns and "quantity" in out.columns:
        out["unit_price_after_discount"] = np.where(
            out["quantity"] > 0,
            np.round(out["sales"] / out["quantity"], 4),
            np.nan,
        )

    if "order_id" in out.columns and "sales" in out.columns:
        out["order_total_sales"] = np.round(
            out.groupby("order_id")["sales"].transform("sum"), 4
        )
        out["order_item_count"] = (
            out.groupby("order_id")["sales"].transform("count").astype("int64")
        )

    return out


def build_star_schema_tables(cleaned_df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Split the cleaned dataset into Oracle-ready star schema dimension and fact tables.

    Uses deterministic surrogate keys for Dim_Product, Dim_Region, and Dim_Customer
    to handle real-world key anomalies (e.g., Product IDs shared by multiple names).
    """
    # Dim_Date covers every unique order_date and ship_date
    all_dates = pd.concat(
        [cleaned_df["order_date"], cleaned_df["ship_date"]], ignore_index=True
    ).dropna().drop_duplicates().sort_values()

    dim_date = pd.DataFrame({"full_date": all_dates})
    dim_date["date_key"] = dim_date["full_date"].dt.strftime("%Y%m%d").astype("int64")
    dim_date["year"] = dim_date["full_date"].dt.year.astype("int64")
    dim_date["quarter_num"] = dim_date["full_date"].dt.quarter.astype("int64")
    dim_date["quarter_label"] = "Q" + dim_date["quarter_num"].astype(str)
    dim_date["month_num"] = dim_date["full_date"].dt.month.astype("int64")
    dim_date["month_name"] = dim_date["full_date"].dt.month_name()
    dim_date["month_abbr"] = dim_date["full_date"].dt.strftime("%b")
    dim_date["year_month"] = dim_date["full_date"].dt.strftime("%Y-%m")
    dim_date = dim_date[
        [
            "date_key",
            "full_date",
            "year",
            "quarter_num",
            "quarter_label",
            "month_num",
            "month_name",
            "month_abbr",
            "year_month",
        ]
    ].reset_index(drop=True)

    # Dim_Product
    product_cols = ["product_id", "category", "sub_category", "product_name"]
    dim_product = (
        cleaned_df[product_cols]
        .drop_duplicates()
        .sort_values(product_cols)
        .reset_index(drop=True)
    )
    dim_product.insert(0, "product_key", range(1, len(dim_product) + 1))

    # Dim_Region
    region_cols = ["region", "country", "state", "city", "postal_code"]
    dim_region = (
        cleaned_df[region_cols]
        .drop_duplicates()
        .sort_values(region_cols)
        .reset_index(drop=True)
    )
    dim_region.insert(0, "region_key", range(1, len(dim_region) + 1))

    # Dim_Customer
    customer_cols = ["customer_id", "customer_name", "segment"]
    dim_customer = (
        cleaned_df[customer_cols]
        .drop_duplicates()
        .sort_values(customer_cols)
        .reset_index(drop=True)
    )
    dim_customer.insert(0, "customer_key", range(1, len(dim_customer) + 1))

    # Fact_Sales
    fact = cleaned_df.copy()
    fact["order_date_key"] = fact["order_date"].dt.strftime("%Y%m%d").astype("int64")
    fact["ship_date_key"] = fact["ship_date"].dt.strftime("%Y%m%d").astype("int64")

    fact = fact.merge(dim_product, on=product_cols, how="left")
    fact = fact.merge(dim_region, on=region_cols, how="left")
    fact = fact.merge(dim_customer, on=customer_cols, how="left")

    fact_sales = fact[
        [
            "row_id",
            "order_id",
            "order_date_key",
            "ship_date_key",
            "product_key",
            "region_key",
            "customer_key",
            "ship_mode",
            "sales",
            "quantity",
            "discount",
            "profit",
            "shipping_days",
            "profit_margin_pct",
        ]
    ].copy()
    fact_sales.insert(0, "sales_id", range(1, len(fact_sales) + 1))

    return {
        "dim_date": dim_date,
        "dim_product": dim_product,
        "dim_region": dim_region,
        "dim_customer": dim_customer,
        "fact_sales": fact_sales,
    }


def export_processed_datasets(
    cleaned_df: pd.DataFrame,
    output_dir: str | Path = DEFAULT_PROCESSED_DIR,
) -> dict[str, Path]:
    """Export cleaned flat CSV and Oracle star-schema CSVs in UTF-8 encoding."""
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    exported_files: dict[str, Path] = {}

    flat_df = cleaned_df.copy()
    for dcol in ("order_date", "ship_date"):
        if dcol in flat_df.columns:
            flat_df[dcol] = flat_df[dcol].dt.strftime("%Y-%m-%d")

    flat_path = out_path / "cleaned_superstore_sales.csv"
    flat_df.to_csv(flat_path, index=False, encoding="utf-8")
    exported_files["cleaned_superstore_sales"] = flat_path

    star_tables = build_star_schema_tables(cleaned_df)
    for table_name, table_df in star_tables.items():
        export_df = table_df.copy()
        if "full_date" in export_df.columns:
            export_df["full_date"] = export_df["full_date"].dt.strftime("%Y-%m-%d")
        csv_path = out_path / f"{table_name}.csv"
        export_df.to_csv(csv_path, index=False, encoding="utf-8")
        exported_files[table_name] = csv_path

    return exported_files
