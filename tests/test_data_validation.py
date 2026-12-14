"""Automated validation and data-quality tests for Stage 1.

Covers every required test case in Section 9 using both targeted
edge-case fixtures and the actual uploaded Kaggle Superstore CSV.
"""

from __future__ import annotations

import pandas as pd
import pytest

from src.data_cleaning import build_star_schema_tables, clean_sales_data
from src.data_loader import DEFAULT_RAW_PATH, load_raw_csv
from src.data_validation import (
    calculate_percentage_difference,
    validate_pipeline_outputs,
)


def _sample_valid_raw_df() -> pd.DataFrame:
    """Create a minimal synthetic raw DataFrame matching Superstore schema."""
    return pd.DataFrame(
        {
            "Row ID": [1, 2],
            "Order ID": ["ORD-1001", "ORD-1002"],
            "Order Date": ["1/15/2023", "2/20/2023"],
            "Ship Date": ["1/18/2023", "2/24/2023"],
            "Ship Mode": ["Second Class", "Standard Class"],
            "Customer ID": ["CUST-1", "CUST-2"],
            "Customer Name": ["Alice", "Bob"],
            "Segment": ["Consumer", "Corporate"],
            "Country": ["United States", "United States"],
            "City": ["New York", "Boston"],
            "State": ["New York", "Massachusetts"],
            "Postal Code": [10001, 2110],
            "Region": ["East", "East"],
            "Product ID": ["PROD-1", "PROD-2"],
            "Category": ["Technology", "Furniture"],
            "Sub-Category": ["Phones", "Chairs"],
            "Product Name": ["Phone X", "Chair Y"],
            "Sales": [500.0, 250.0],
            "Quantity": [2, 1],
            "Discount": [0.0, 0.1],
            "Profit": [120.0, 30.0],
        }
    )


def test_missing_critical_values_not_imputed_with_zero_or_mean() -> None:
    df = _sample_valid_raw_df()
    df.loc[1, "Sales"] = None
    cleaned, report = clean_sales_data(df)
    assert len(cleaned) == 1
    assert report.rows_dropped_missing_critical == 1
    assert cleaned["sales"].sum() == pytest.approx(500.0)


def test_missing_product_or_region_values_caught() -> None:
    df = _sample_valid_raw_df()
    df.loc[0, "Product ID"] = ""
    df.loc[1, "Region"] = None
    cleaned, report = clean_sales_data(df)
    assert len(cleaned) == 0
    assert report.rows_dropped_missing_critical == 2


def test_duplicate_business_records_removed() -> None:
    df = _sample_valid_raw_df()
    dup_row = df.iloc[[0]].copy()
    dup_row["Row ID"] = 999
    df_with_dup = pd.concat([df, dup_row], ignore_index=True)

    cleaned, report = clean_sales_data(df_with_dup)
    assert report.content_duplicates_detected == 1
    assert report.duplicate_row_ids_removed == [999]
    assert len(cleaned) == 2


def test_negative_sales_preserved_as_returns_or_refunds() -> None:
    df = _sample_valid_raw_df()
    df.loc[1, "Sales"] = -75.0
    cleaned, report = clean_sales_data(df)
    assert len(cleaned) == 2
    assert report.negative_sales_records == 1
    assert bool(cleaned.loc[1, "is_return_or_refund"]) is True
    assert cleaned["sales"].sum() == pytest.approx(425.0)


def test_invalid_date_values_handled_safely() -> None:
    df = _sample_valid_raw_df()
    df.loc[1, "Order Date"] = "not-a-date"
    cleaned, report = clean_sales_data(df)
    assert report.invalid_order_dates == 1
    assert len(cleaned) == 1
    assert report.rows_dropped_missing_critical == 1


def test_empty_dataset_handled_gracefully() -> None:
    empty_df = _sample_valid_raw_df().iloc[0:0].copy()
    cleaned, report = clean_sales_data(empty_df)
    assert cleaned.empty
    assert report.original_row_count == 0
    assert report.cleaned_row_count == 0


def test_incorrect_data_types_coerced_properly() -> None:
    df = _sample_valid_raw_df()
    df["Sales"] = ["500.25", "bad_number"]
    df["Quantity"] = ["2", "3"]
    cleaned, report = clean_sales_data(df)
    assert len(cleaned) == 1
    assert report.rows_dropped_missing_critical == 1
    assert cleaned["sales"].dtype == "float64"
    assert cleaned["quantity"].dtype == "int64"
    assert cleaned.loc[0, "postal_code"] == "10001"


def test_postal_code_leading_zero_preserved() -> None:
    df = _sample_valid_raw_df()
    cleaned, report = clean_sales_data(df)
    assert cleaned.loc[1, "postal_code"] == "02110"
    assert report.postal_codes_zero_padded == 1


def test_sales_reconciliation_percentage_and_zero_guard() -> None:
    assert calculate_percentage_difference(0.0, 0.0) == 0.0
    assert calculate_percentage_difference(0.0, 10.0) == float("inf")
    assert calculate_percentage_difference(1000.0, 999.5) == pytest.approx(0.05)

    raw_df = _sample_valid_raw_df()
    cleaned_df, report = clean_sales_data(raw_df)
    star_tables = build_star_schema_tables(cleaned_df)
    # Introduce an artificial sales mismatch > 0.1% in fact_sales
    star_tables["fact_sales"]["sales"] = star_tables["fact_sales"]["sales"] * 0.95
    validation = validate_pipeline_outputs(raw_df, cleaned_df, star_tables, report)
    assert validation["overall_status"] == "FAIL"


def test_actual_superstore_dataset_end_to_end() -> None:
    assert DEFAULT_RAW_PATH.exists(), f"Missing raw CSV: {DEFAULT_RAW_PATH}"
    raw_df, encoding = load_raw_csv(DEFAULT_RAW_PATH)
    assert encoding == "cp1252"
    assert raw_df.shape == (9994, 21)

    cleaned_df, report = clean_sales_data(raw_df)
    assert report.original_row_count == 9994
    assert report.content_duplicates_detected == 1
    assert report.duplicate_row_ids_removed == [3407]
    assert report.cleaned_row_count == 9993
    assert len(cleaned_df) == 9993
    assert report.negative_sales_records == 0
    assert report.negative_profit_records == 1870
    assert report.invalid_order_dates == 0
    assert report.invalid_ship_dates == 0

    star_tables = build_star_schema_tables(cleaned_df)
    validation = validate_pipeline_outputs(raw_df, cleaned_df, star_tables, report)
    assert validation["overall_status"] == "PASS"
    assert validation["metrics"]["raw_vs_cleaned_diff_pct"] <= 0.1
    assert validation["metrics"]["cleaned_vs_fact_diff_pct"] == 0.0
