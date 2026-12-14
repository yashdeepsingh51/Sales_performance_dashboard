"""Data validation and cross-layer reconciliation utilities.

Reconciles row counts, total sales (within 0.1%), top 10 products,
monthly sales totals, and star-schema referential integrity across
raw CSV, cleaned CSV, and Oracle-ready star-schema CSVs.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from src.data_cleaning import CleaningReport

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_REPORTS_DIR = PROJECT_ROOT / "data" / "reports"
SALES_TOLERANCE_PCT = 0.1


def calculate_percentage_difference(source_val: float, compared_val: float) -> float:
    """Compute percentage difference: ABS(source - compared) / ABS(source) * 100.

    Handles zero source totals explicitly without division-by-zero errors.
    """
    if source_val == 0:
        return 0.0 if compared_val == 0 else float("inf")
    return abs(source_val - compared_val) / abs(source_val) * 100.0


def validate_pipeline_outputs(
    raw_df: pd.DataFrame,
    cleaned_df: pd.DataFrame,
    star_tables: dict[str, pd.DataFrame],
    cleaning_report: CleaningReport,
    tolerance_pct: float = SALES_TOLERANCE_PCT,
) -> dict[str, Any]:
    """Run all automated reconciliation and data-quality checks.

    Returns:
        Structured validation results dictionary with PASS/FAIL per check.
    """
    checks: list[dict[str, Any]] = []

    raw_rows = int(len(raw_df))
    cleaned_rows = int(len(cleaned_df))
    fact_rows = int(len(star_tables["fact_sales"]))

    raw_sales = float(raw_df["Sales"].sum()) if "Sales" in raw_df.columns else 0.0
    cleaned_sales = float(cleaned_df["sales"].sum()) if "sales" in cleaned_df.columns else 0.0
    fact_sales = float(star_tables["fact_sales"]["sales"].sum())

    raw_vs_cleaned_pct = calculate_percentage_difference(raw_sales, cleaned_sales)
    cleaned_vs_fact_pct = calculate_percentage_difference(cleaned_sales, fact_sales)

    # Check 1: Row reconciliation (Raw - Removed == Cleaned == Fact)
    expected_cleaned = raw_rows - cleaning_report.records_removed_total
    row_match = (cleaned_rows == expected_cleaned) and (cleaned_rows == fact_rows)
    checks.append(
        {
            "check_name": "Row Count Reconciliation (Raw - Removed = Cleaned = Fact)",
            "expected": f"{expected_cleaned} (raw={raw_rows}, removed={cleaning_report.records_removed_total})",
            "actual": f"cleaned={cleaned_rows}, fact_sales={fact_rows}",
            "status": "PASS" if row_match else "FAIL",
        }
    )

    # Check 2: Total sales reconciliation Raw vs Cleaned (<= 0.1%)
    checks.append(
        {
            "check_name": "Total Sales Reconciliation (Raw CSV vs Cleaned CSV <= 0.1%)",
            "expected": f"<= {tolerance_pct}% diff from {raw_sales:,.4f}",
            "actual": f"{cleaned_sales:,.4f} (diff={raw_vs_cleaned_pct:.6f}%)",
            "status": "PASS" if raw_vs_cleaned_pct <= tolerance_pct else "FAIL",
        }
    )

    # Check 3: Total sales reconciliation Cleaned vs Star Schema Fact (<= 0.1%)
    checks.append(
        {
            "check_name": "Total Sales Reconciliation (Cleaned CSV vs Fact_Sales CSV <= 0.1%)",
            "expected": f"<= {tolerance_pct}% diff from {cleaned_sales:,.4f}",
            "actual": f"{fact_sales:,.4f} (diff={cleaned_vs_fact_pct:.6f}%)",
            "status": "PASS" if cleaned_vs_fact_pct <= tolerance_pct else "FAIL",
        }
    )

    # Check 4: Zero nulls in critical cleaned columns
    critical_cols = [
        "order_id",
        "order_date",
        "ship_date",
        "product_id",
        "region",
        "sales",
        "quantity",
    ]
    null_critical = int(cleaned_df[critical_cols].isna().sum().sum())
    checks.append(
        {
            "check_name": "Critical Columns Non-Null Check",
            "expected": "0 nulls",
            "actual": f"{null_critical} nulls",
            "status": "PASS" if null_critical == 0 else "FAIL",
        }
    )

    # Check 5: Zero business duplicates in cleaned dataset
    business_cols = [c for c in cleaned_df.columns if c not in {"row_id"} and not c.startswith("is_") and c not in {
        "order_year", "order_month", "order_month_name", "order_month_abbr",
        "order_quarter_num", "order_quarter", "order_year_month",
        "shipping_days", "profit_margin_pct", "unit_price_after_discount",
        "order_total_sales", "order_item_count",
    }]
    remaining_dups = int(cleaned_df.duplicated(subset=business_cols).sum())
    checks.append(
        {
            "check_name": "Zero Remaining Duplicate Business Records",
            "expected": "0 duplicates",
            "actual": f"{remaining_dups} duplicates",
            "status": "PASS" if remaining_dups == 0 else "FAIL",
        }
    )

    # Check 6: Date validity & ship_date >= order_date
    invalid_dates = int(
        cleaned_df["order_date"].isna().sum() + cleaned_df["ship_date"].isna().sum()
    )
    ship_before_order = int((cleaned_df["ship_date"] < cleaned_df["order_date"]).sum())
    checks.append(
        {
            "check_name": "Date Standardization & Chronological Order Check",
            "expected": "0 invalid dates, 0 ship_date < order_date",
            "actual": f"invalid={invalid_dates}, ship_before_order={ship_before_order}",
            "status": (
                "PASS" if (invalid_dates == 0 and ship_before_order == 0) else "FAIL"
            ),
        }
    )

    # Check 7: Star-schema Foreign Key Integrity
    fk_checks = {
        "order_date_key": set(star_tables["dim_date"]["date_key"]),
        "ship_date_key": set(star_tables["dim_date"]["date_key"]),
        "product_key": set(star_tables["dim_product"]["product_key"]),
        "region_key": set(star_tables["dim_region"]["region_key"]),
        "customer_key": set(star_tables["dim_customer"]["customer_key"]),
    }
    orphan_fks = 0
    for fk_col, valid_keys in fk_checks.items():
        orphan_fks += int((~star_tables["fact_sales"][fk_col].isin(valid_keys)).sum())
    checks.append(
        {
            "check_name": "Star Schema Foreign Key Referential Integrity",
            "expected": "0 orphan foreign keys",
            "actual": f"{orphan_fks} orphan foreign keys",
            "status": "PASS" if orphan_fks == 0 else "FAIL",
        }
    )

    # Check 8: Top 10 Products reconciliation (Cleaned flat vs Star Schema)
    top10_flat = (
        cleaned_df.groupby("product_name", as_index=False)["sales"]
        .sum()
        .sort_values("sales", ascending=False)
        .head(10)
        .reset_index(drop=True)
    )
    fact_with_prod = star_tables["fact_sales"].merge(
        star_tables["dim_product"][["product_key", "product_name"]],
        on="product_key",
        how="left",
    )
    top10_star = (
        fact_with_prod.groupby("product_name", as_index=False)["sales"]
        .sum()
        .sort_values("sales", ascending=False)
        .head(10)
        .reset_index(drop=True)
    )
    top10_match = (
        list(top10_flat["product_name"]) == list(top10_star["product_name"])
        and (top10_flat["sales"].round(4) == top10_star["sales"].round(4)).all()
    )
    checks.append(
        {
            "check_name": "Top 10 Products Reconciliation (Cleaned vs Star Schema)",
            "expected": "Identical Top 10 product ranking and sales",
            "actual": "Exact match" if top10_match else "Mismatch detected",
            "status": "PASS" if top10_match else "FAIL",
        }
    )

    # Check 9: Monthly Sales reconciliation (Cleaned flat vs Star Schema)
    monthly_flat = (
        cleaned_df.groupby("order_year_month", as_index=False)["sales"]
        .sum()
        .sort_values("order_year_month")
        .reset_index(drop=True)
    )
    fact_with_date = star_tables["fact_sales"].merge(
        star_tables["dim_date"][["date_key", "year_month"]],
        left_on="order_date_key",
        right_on="date_key",
        how="left",
    )
    monthly_star = (
        fact_with_date.groupby("year_month", as_index=False)["sales"]
        .sum()
        .sort_values("year_month")
        .reset_index(drop=True)
    )
    monthly_match = (
        list(monthly_flat["order_year_month"]) == list(monthly_star["year_month"])
        and (monthly_flat["sales"].round(4) == monthly_star["sales"].round(4)).all()
    )
    checks.append(
        {
            "check_name": "Monthly Sales Reconciliation (Cleaned vs Star Schema)",
            "expected": f"Identical {len(monthly_flat)} monthly totals",
            "actual": "Exact match" if monthly_match else "Mismatch detected",
            "status": "PASS" if monthly_match else "FAIL",
        }
    )

    overall_pass = all(c["status"] == "PASS" for c in checks)

    return {
        "overall_status": "PASS" if overall_pass else "FAIL",
        "metrics": {
            "raw_row_count": raw_rows,
            "cleaned_row_count": cleaned_rows,
            "fact_sales_row_count": fact_rows,
            "raw_total_sales": round(raw_sales, 4),
            "cleaned_total_sales": round(cleaned_sales, 4),
            "fact_sales_total_sales": round(fact_sales, 4),
            "raw_vs_cleaned_diff_pct": round(raw_vs_cleaned_pct, 6),
            "cleaned_vs_fact_diff_pct": round(cleaned_vs_fact_pct, 6),
            "tolerance_pct": tolerance_pct,
        },
        "checks": checks,
    }


def save_validation_and_quality_reports(
    validation_result: dict[str, Any],
    cleaning_report: CleaningReport,
    reports_dir: str | Path = DEFAULT_REPORTS_DIR,
) -> dict[str, Path]:
    """Write machine-readable JSON and human-readable Markdown reports."""
    out_dir = Path(reports_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    val_json_path = out_dir / "validation_report.json"
    val_md_path = out_dir / "validation_report.md"
    dq_json_path = out_dir / "data_quality_report.json"
    dq_md_path = out_dir / "data_quality_report.md"

    val_json_path.write_text(json.dumps(validation_result, indent=2), encoding="utf-8")
    dq_json_path.write_text(
        json.dumps(cleaning_report.to_dict(), indent=2), encoding="utf-8"
    )

    # Markdown: Validation Report
    m = validation_result["metrics"]
    val_lines = [
        "# Stage 1 Validation & Reconciliation Report",
        "",
        f"**Overall Status:** `{validation_result['overall_status']}`",
        "",
        "## Reconciliation Metrics",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Original Raw CSV Row Count | {m['raw_row_count']:,} |",
        f"| Cleaned CSV Row Count | {m['cleaned_row_count']:,} |",
        f"| Oracle `fact_sales` CSV Row Count | {m['fact_sales_row_count']:,} |",
        f"| Raw CSV Total Sales | ${m['raw_total_sales']:,.4f} |",
        f"| Cleaned CSV Total Sales | ${m['cleaned_total_sales']:,.4f} |",
        f"| Oracle `fact_sales` CSV Total Sales | ${m['fact_sales_total_sales']:,.4f} |",
        f"| Raw vs Cleaned Difference (%) | {m['raw_vs_cleaned_diff_pct']:.6f}% (Limit: <= {m['tolerance_pct']}%) |",
        f"| Cleaned vs Fact_Sales Difference (%) | {m['cleaned_vs_fact_diff_pct']:.6f}% (Limit: <= {m['tolerance_pct']}%) |",
        "",
        "## Check Results",
        "",
        "| Check | Expected | Actual | Status |",
        "|---|---|---|---|",
    ]
    for chk in validation_result["checks"]:
        val_lines.append(
            f"| {chk['check_name']} | {chk['expected']} | {chk['actual']} | **{chk['status']}** |"
        )
    val_md_path.write_text("\n".join(val_lines) + "\n", encoding="utf-8")

    # Markdown: Data Quality Report
    dq = cleaning_report.to_dict()
    total_nulls = sum(dq["null_values_detected"].values())
    dq_lines = [
        "# Data Quality Report",
        "",
        "## Summary Counts",
        "",
        "| Data Quality Metric | Count |",
        "|---|---|",
        f"| Original Row Count | {dq['original_row_count']:,} |",
        f"| Cleaned Row Count | {dq['cleaned_row_count']:,} |",
        f"| Records Removed Total | {dq['records_removed_total']:,} |",
        f"| Exact Duplicates (All Columns) | {dq['exact_duplicates_detected']:,} |",
        f"| Business Duplicates (Excl. `row_id`) | {dq['content_duplicates_detected']:,} |",
        f"| Removed Duplicate `row_id` Values | {dq['duplicate_row_ids_removed']} |",
        f"| Total Null Values Detected | {total_nulls:,} |",
        f"| Negative Sales Records | {dq['negative_sales_records']:,} |",
        f"| Zero Sales Records | {dq['zero_sales_records']:,} |",
        f"| Negative Profit Records (Loss Orders Preserved) | {dq['negative_profit_records']:,} |",
        f"| Invalid Order Dates | {dq['invalid_order_dates']:,} |",
        f"| Invalid Ship Dates | {dq['invalid_ship_dates']:,} |",
        f"| Ship Date Before Order Date | {dq['ship_before_order_count']:,} |",
        f"| Postal Codes Zero-Padded to 5 Digits | {dq['postal_codes_zero_padded']:,} |",
        "",
        "## Documented Cleaning Decisions",
        "",
    ]
    for idx, decision in enumerate(dq["cleaning_decisions"], start=1):
        dq_lines.append(f"{idx}. {decision}")
    dq_lines.append("")
    dq_lines.append("## Records Modified Notes")
    dq_lines.append("")
    for note in dq["records_modified_notes"]:
        dq_lines.append(f"- {note}")
    dq_md_path.write_text("\n".join(dq_lines) + "\n", encoding="utf-8")

    return {
        "validation_json": val_json_path,
        "validation_md": val_md_path,
        "data_quality_json": dq_json_path,
        "data_quality_md": dq_md_path,
    }
