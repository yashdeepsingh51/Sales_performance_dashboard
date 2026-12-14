"""Data loader and raw dataset inspection utilities.

Reads the original raw Kaggle CSV in read-only mode without modifying it,
auto-detects file encoding, and produces a comprehensive inspection summary.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

DEFAULT_RAW_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "raw" / "Sample - Superstore.csv"
)


def load_raw_csv(
    file_path: str | Path = DEFAULT_RAW_PATH,
    encodings: tuple[str, ...] = ("utf-8", "cp1252", "latin1"),
) -> tuple[pd.DataFrame, str]:
    """Load a CSV file without altering it, trying supported encodings in order.

    Args:
        file_path: Path to the raw CSV file.
        encodings: Tuple of encodings to attempt sequentially.

    Returns:
        Tuple of (loaded DataFrame, encoding string that succeeded).

    Raises:
        FileNotFoundError: If the CSV file does not exist.
        UnicodeDecodeError: If none of the provided encodings can decode the file.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Raw dataset not found at: {path}")

    last_error: Exception | None = None
    for encoding in encodings:
        try:
            df = pd.read_csv(path, encoding=encoding)
            return df, encoding
        except UnicodeDecodeError as exc:
            last_error = exc

    raise UnicodeDecodeError(
        "utf-8",
        b"",
        0,
        1,
        f"Failed to decode {path} with encodings {encodings}: {last_error}",
    )


def inspect_dataset(df: pd.DataFrame) -> dict[str, Any]:
    """Inspect a DataFrame and return structural and data-quality metadata.

    Args:
        df: Raw DataFrame to inspect.

    Returns:
        Dictionary containing shape, columns, dtypes, sample rows, summary
        statistics, null counts, duplicate counts, column roles, and anomaly counts.
    """
    cols_excluding_row_id = [c for c in df.columns if c.strip().lower() != "row id"]

    date_cols = [c for c in df.columns if "date" in c.lower()]
    sales_qty_cols = [
        c
        for c in df.columns
        if c.strip().lower() in {"sales", "quantity", "discount", "profit"}
    ]
    product_region_cols = [
        c
        for c in df.columns
        if c.strip().lower()
        in {
            "product id",
            "product name",
            "category",
            "sub-category",
            "region",
            "country",
            "state",
            "city",
            "postal code",
        }
    ]

    neg_sales_count = int((df["Sales"] < 0).sum()) if "Sales" in df.columns else 0
    zero_sales_count = int((df["Sales"] == 0).sum()) if "Sales" in df.columns else 0
    neg_profit_count = int((df["Profit"] < 0).sum()) if "Profit" in df.columns else 0

    return {
        "shape": df.shape,
        "row_count": int(len(df)),
        "column_count": int(df.shape[1]),
        "columns": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "head": df.head(5),
        "tail": df.tail(5),
        "describe": df.describe(include="all"),
        "null_counts": {col: int(cnt) for col, cnt in df.isnull().sum().items()},
        "total_nulls": int(df.isnull().sum().sum()),
        "exact_duplicate_rows": int(df.duplicated().sum()),
        "content_duplicate_rows_excl_row_id": (
            int(df.duplicated(subset=cols_excluding_row_id).sum())
            if cols_excluding_row_id
            else 0
        ),
        "date_columns": date_cols,
        "sales_quantity_columns": sales_qty_cols,
        "product_region_columns": product_region_cols,
        "negative_sales_count": neg_sales_count,
        "zero_sales_count": zero_sales_count,
        "negative_profit_count": neg_profit_count,
        "raw_total_sales": (
            float(df["Sales"].sum()) if "Sales" in df.columns else 0.0
        ),
    }


def print_inspection_summary(summary: dict[str, Any], encoding: str) -> None:
    """Print a readable dataset inspection report to stdout."""
    print("=" * 70)
    print("RAW DATASET INSPECTION SUMMARY")
    print("=" * 70)
    print(f"Detected Encoding     : {encoding}")
    print(f"Dataset Shape         : {summary['shape']} (rows, cols)")
    print(f"Total Null Values     : {summary['total_nulls']}")
    print(f"Exact Duplicates      : {summary['exact_duplicate_rows']}")
    print(
        "Duplicates (excl RowID): "
        f"{summary['content_duplicate_rows_excl_row_id']}"
    )
    print(f"Date Columns          : {summary['date_columns']}")
    print(f"Sales/Metric Columns  : {summary['sales_quantity_columns']}")
    print(f"Product/Region Cols   : {summary['product_region_columns']}")
    print(f"Negative Sales Rows   : {summary['negative_sales_count']}")
    print(f"Zero Sales Rows       : {summary['zero_sales_count']}")
    print(f"Negative Profit Rows  : {summary['negative_profit_count']}")
    print(f"Raw Total Sales       : {summary['raw_total_sales']:,.4f}")
    print("\nFirst 5 Rows:")
    print(summary["head"].to_string())
    print("\nLast 5 Rows:")
    print(summary["tail"].to_string())
    print("\nColumn Data Types:")
    for col, dtype in summary["dtypes"].items():
        print(f"  - {col:<16}: {dtype} (nulls={summary['null_counts'][col]})")
    print("=" * 70)


if __name__ == "__main__":
    raw_df, used_encoding = load_raw_csv()
    inspection = inspect_dataset(raw_df)
    print_inspection_summary(inspection, used_encoding)
