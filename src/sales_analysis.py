"""Exploratory Data Analysis (EDA), chart generation, and Stage 1 orchestrator.

Executes the full reproducible Stage 1 workflow:
1. Load and inspect the untouched raw Kaggle CSV.
2. Clean, standardize, and engineer analytical features.
3. Export cleaned CSV and Oracle star-schema CSVs to `data/processed/`.
4. Compute KPIs and EDA tables (monthly, yearly, regional, category, top 10 products).
5. Generate Matplotlib/Seaborn charts in `data/reports/charts/`.
6. Run and save validation & data-quality reports in `data/reports/`.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd
import seaborn as sns

from src.data_cleaning import (
    DEFAULT_PROCESSED_DIR,
    build_star_schema_tables,
    clean_sales_data,
    export_processed_datasets,
)
from src.data_loader import DEFAULT_RAW_PATH, inspect_dataset, load_raw_csv, print_inspection_summary
from src.data_validation import (
    DEFAULT_REPORTS_DIR,
    save_validation_and_quality_reports,
    validate_pipeline_outputs,
)


def compute_eda_metrics(cleaned_df: pd.DataFrame) -> dict[str, Any]:
    """Compute all core KPIs and grouped EDA tables from the cleaned dataset."""
    total_sales = float(cleaned_df["sales"].sum())
    total_orders = int(cleaned_df["order_id"].nunique())
    total_quantity = int(cleaned_df["quantity"].sum())
    total_profit = float(cleaned_df["profit"].sum())
    unique_product_ids = int(cleaned_df["product_id"].nunique())
    unique_product_names = int(cleaned_df["product_name"].nunique())
    unique_customers = int(cleaned_df["customer_id"].nunique())
    aov = total_sales / total_orders if total_orders > 0 else 0.0
    profit_margin_pct = (total_profit / total_sales * 100.0) if total_sales != 0 else 0.0

    monthly_sales = (
        cleaned_df.groupby(
            ["order_year", "order_month", "order_year_month"], as_index=False
        )
        .agg(
            total_sales=("sales", "sum"),
            total_profit=("profit", "sum"),
            total_orders=("order_id", "nunique"),
            total_quantity=("quantity", "sum"),
        )
        .sort_values(["order_year", "order_month"])
        .reset_index(drop=True)
    )

    yearly_sales = (
        cleaned_df.groupby("order_year", as_index=False)
        .agg(
            total_sales=("sales", "sum"),
            total_profit=("profit", "sum"),
            total_orders=("order_id", "nunique"),
            total_quantity=("quantity", "sum"),
        )
        .sort_values("order_year")
        .reset_index(drop=True)
    )
    yearly_sales["yoy_growth_pct"] = yearly_sales["total_sales"].pct_change() * 100.0

    regional_sales = (
        cleaned_df.groupby("region", as_index=False)
        .agg(
            total_sales=("sales", "sum"),
            total_profit=("profit", "sum"),
            total_orders=("order_id", "nunique"),
            total_quantity=("quantity", "sum"),
        )
        .sort_values("total_sales", ascending=False)
        .reset_index(drop=True)
    )
    regional_sales["sales_share_pct"] = (
        regional_sales["total_sales"] / total_sales * 100.0
    )
    regional_sales["profit_margin_pct"] = (
        regional_sales["total_profit"] / regional_sales["total_sales"] * 100.0
    )

    category_sales = (
        cleaned_df.groupby("category", as_index=False)
        .agg(
            total_sales=("sales", "sum"),
            total_profit=("profit", "sum"),
            total_orders=("order_id", "nunique"),
            total_quantity=("quantity", "sum"),
        )
        .sort_values("total_sales", ascending=False)
        .reset_index(drop=True)
    )
    category_sales["sales_share_pct"] = (
        category_sales["total_sales"] / total_sales * 100.0
    )
    category_sales["profit_margin_pct"] = (
        category_sales["total_profit"] / category_sales["total_sales"] * 100.0
    )

    subcategory_sales = (
        cleaned_df.groupby(["category", "sub_category"], as_index=False)
        .agg(
            total_sales=("sales", "sum"),
            total_profit=("profit", "sum"),
            total_quantity=("quantity", "sum"),
        )
        .sort_values("total_sales", ascending=False)
        .reset_index(drop=True)
    )

    top_10_products = (
        cleaned_df.groupby(["product_name", "category", "sub_category"], as_index=False)
        .agg(
            total_sales=("sales", "sum"),
            total_profit=("profit", "sum"),
            total_quantity=("quantity", "sum"),
            total_orders=("order_id", "nunique"),
        )
        .sort_values("total_sales", ascending=False)
        .head(10)
        .reset_index(drop=True)
    )

    bottom_profit_subcategories = (
        subcategory_sales.sort_values("total_profit", ascending=True)
        .head(5)
        .reset_index(drop=True)
    )

    return {
        "kpis": {
            "total_sales": round(total_sales, 4),
            "total_orders": total_orders,
            "total_quantity": total_quantity,
            "average_order_value": round(aov, 4),
            "total_profit": round(total_profit, 4),
            "profit_margin_pct": round(profit_margin_pct, 4),
            "unique_product_ids": unique_product_ids,
            "unique_product_names": unique_product_names,
            "unique_customers": unique_customers,
        },
        "monthly_sales": monthly_sales,
        "yearly_sales": yearly_sales,
        "regional_sales": regional_sales,
        "category_sales": category_sales,
        "subcategory_sales": subcategory_sales,
        "top_10_products": top_10_products,
        "bottom_profit_subcategories": bottom_profit_subcategories,
    }


def generate_eda_charts(
    cleaned_df: pd.DataFrame,
    eda: dict[str, Any],
    charts_dir: Path,
) -> list[Path]:
    """Create and save clean Matplotlib/Seaborn charts for EDA."""
    charts_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", palette="deep")
    saved_paths: list[Path] = []

    # 1. Monthly Sales Trend
    fig, ax = plt.subplots(figsize=(12, 5))
    monthly = eda["monthly_sales"]
    ax.plot(
        monthly["order_year_month"],
        monthly["total_sales"],
        marker="o",
        linewidth=2,
        color="#1f77b4",
    )
    ax.set_title("Monthly Sales Trend (2014–2017)", fontsize=14, fontweight="bold")
    ax.set_xlabel("Order Year-Month")
    ax.set_ylabel("Total Sales ($)")
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    tick_idx = list(range(0, len(monthly), 3))
    ax.set_xticks(tick_idx)
    ax.set_xticklabels(
        monthly["order_year_month"].iloc[tick_idx], rotation=45, ha="right"
    )
    plt.tight_layout()
    p1 = charts_dir / "01_monthly_sales_trend.png"
    fig.savefig(p1, dpi=150)
    plt.close(fig)
    saved_paths.append(p1)

    # 2. Regional Sales Comparison
    fig, ax = plt.subplots(figsize=(8, 5))
    reg = eda["regional_sales"]
    bars = sns.barplot(data=reg, x="region", y="total_sales", ax=ax, hue="region", legend=False)
    ax.set_title("Total Sales by Region", fontsize=14, fontweight="bold")
    ax.set_xlabel("Region")
    ax.set_ylabel("Total Sales ($)")
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    for container in bars.containers:
        ax.bar_label(container, fmt="$%.0f", padding=3, fontsize=9)
    plt.tight_layout()
    p2 = charts_dir / "02_regional_sales_comparison.png"
    fig.savefig(p2, dpi=150)
    plt.close(fig)
    saved_paths.append(p2)

    # 3. Category Sales & Profit
    fig, ax = plt.subplots(figsize=(9, 5))
    cat = eda["category_sales"].melt(
        id_vars="category",
        value_vars=["total_sales", "total_profit"],
        var_name="Metric",
        value_name="Amount",
    )
    cat["Metric"] = cat["Metric"].replace(
        {"total_sales": "Total Sales", "total_profit": "Total Profit"}
    )
    sns.barplot(data=cat, x="category", y="Amount", hue="Metric", ax=ax)
    ax.set_title("Category-wise Sales vs. Profit", fontsize=14, fontweight="bold")
    ax.set_xlabel("Product Category")
    ax.set_ylabel("Amount ($)")
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    plt.tight_layout()
    p3 = charts_dir / "03_category_sales_and_profit.png"
    fig.savefig(p3, dpi=150)
    plt.close(fig)
    saved_paths.append(p3)

    # 4. Top 10 Products by Sales
    fig, ax = plt.subplots(figsize=(11, 6))
    top10 = eda["top_10_products"].sort_values("total_sales", ascending=True).copy()
    top10["short_name"] = top10["product_name"].str.slice(0, 42) + top10[
        "product_name"
    ].apply(lambda s: "..." if len(s) > 42 else "")
    ax.barh(top10["short_name"], top10["total_sales"], color="#2a9d8f")
    ax.set_title("Top 10 Products by Total Sales", fontsize=14, fontweight="bold")
    ax.set_xlabel("Total Sales ($)")
    ax.set_ylabel("Product Name")
    ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    for i, val in enumerate(top10["total_sales"]):
        ax.text(val + 500, i, f"${val:,.0f}", va="center", fontsize=8)
    ax.set_xlim(0, top10["total_sales"].max() * 1.15)
    plt.tight_layout()
    p4 = charts_dir / "04_top_10_products_by_sales.png"
    fig.savefig(p4, dpi=150)
    plt.close(fig)
    saved_paths.append(p4)

    # 5. Yearly Sales by Region
    fig, ax = plt.subplots(figsize=(10, 5))
    yr_reg = (
        cleaned_df.groupby(["order_year", "region"], as_index=False)["sales"]
        .sum()
        .sort_values(["order_year", "region"])
    )
    sns.lineplot(
        data=yr_reg, x="order_year", y="sales", hue="region", marker="o", linewidth=2, ax=ax
    )
    ax.set_title("Yearly Sales Trend by Region", fontsize=14, fontweight="bold")
    ax.set_xlabel("Year")
    ax.set_ylabel("Total Sales ($)")
    ax.set_xticks(sorted(cleaned_df["order_year"].unique()))
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    plt.tight_layout()
    p5 = charts_dir / "05_yearly_sales_by_region.png"
    fig.savefig(p5, dpi=150)
    plt.close(fig)
    saved_paths.append(p5)

    return saved_paths


def _sanitize_json_value(value: Any) -> Any:
    """Recursively replace NaN/Inf/NA values with None for strict RFC 8259 JSON."""
    if isinstance(value, dict):
        return {k: _sanitize_json_value(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_sanitize_json_value(v) for v in value]
    if hasattr(value, "item"):
        value = value.item()
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if value is pd.NA:
        return None
    return value


def save_eda_outputs(
    eda: dict[str, Any], reports_dir: str | Path = DEFAULT_REPORTS_DIR
) -> dict[str, Path]:
    """Save KPI JSON and EDA breakdown CSVs for documentation and reconciliation."""
    out_dir = Path(reports_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    saved: dict[str, Path] = {}
    kpi_path = out_dir / "eda_kpis.json"
    kpi_payload = _sanitize_json_value(
        {
            "kpis": eda["kpis"],
            "yearly_sales": eda["yearly_sales"].round(4).to_dict(orient="records"),
            "regional_sales": eda["regional_sales"].round(4).to_dict(orient="records"),
            "category_sales": eda["category_sales"].round(4).to_dict(orient="records"),
            "top_10_products": eda["top_10_products"].round(4).to_dict(orient="records"),
            "bottom_profit_subcategories": eda["bottom_profit_subcategories"]
            .round(4)
            .to_dict(orient="records"),
        }
    )
    kpi_path.write_text(
        json.dumps(kpi_payload, indent=2, allow_nan=False), encoding="utf-8"
    )
    saved["eda_kpis_json"] = kpi_path

    for key in (
        "monthly_sales",
        "yearly_sales",
        "regional_sales",
        "category_sales",
        "subcategory_sales",
        "top_10_products",
    ):
        csv_path = out_dir / f"{key}.csv"
        eda[key].round(4).to_csv(csv_path, index=False, encoding="utf-8")
        saved[key] = csv_path

    return saved


def run_stage1_pipeline(
    raw_path: str | Path = DEFAULT_RAW_PATH,
    processed_dir: str | Path = DEFAULT_PROCESSED_DIR,
    reports_dir: str | Path = DEFAULT_REPORTS_DIR,
    verbose: bool = True,
) -> dict[str, Any]:
    """Execute Stage 1 end-to-end and return summary artifacts and metrics."""
    raw_df, encoding = load_raw_csv(raw_path)
    inspection = inspect_dataset(raw_df)
    if verbose:
        print_inspection_summary(inspection, encoding)

    cleaned_df, cleaning_report = clean_sales_data(raw_df)
    star_tables = build_star_schema_tables(cleaned_df)
    exported_data = export_processed_datasets(cleaned_df, output_dir=processed_dir)

    eda = compute_eda_metrics(cleaned_df)
    eda_files = save_eda_outputs(eda, reports_dir=reports_dir)
    chart_files = generate_eda_charts(
        cleaned_df, eda, Path(reports_dir) / "charts"
    )

    validation_result = validate_pipeline_outputs(
        raw_df=raw_df,
        cleaned_df=cleaned_df,
        star_tables=star_tables,
        cleaning_report=cleaning_report,
    )
    report_files = save_validation_and_quality_reports(
        validation_result=validation_result,
        cleaning_report=cleaning_report,
        reports_dir=reports_dir,
    )

    if verbose:
        print("\n" + "=" * 70)
        print("STAGE 1 KPI & VALIDATION SUMMARY")
        print("=" * 70)
        for k, v in eda["kpis"].items():
            print(f"  {k:<24}: {v:,}" if isinstance(v, (int, float)) else f"  {k}: {v}")
        print(f"  Overall Validation Status: {validation_result['overall_status']}")
        print("=" * 70)

    return {
        "encoding": encoding,
        "inspection": inspection,
        "cleaning_report": cleaning_report,
        "eda": eda,
        "validation_result": validation_result,
        "exported_data": exported_data,
        "eda_files": eda_files,
        "chart_files": chart_files,
        "report_files": report_files,
    }


if __name__ == "__main__":
    run_stage1_pipeline(verbose=True)
