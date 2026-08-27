from pathlib import Path
import argparse
import json
from datetime import datetime, timezone
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_INPUT = PROJECT_DIR / "data" / "archive" / "Amazon Sale Report.csv"
DEFAULT_OUTPUT_DIR = PROJECT_DIR / "data" / "cleaned"
COLUMN_ALIASES = {
    "order_id": ["Order ID", "order_id"], "order_date": ["Date", "order_date"],
    "status": ["Status", "status"], "sales_channel": ["Sales Channel ", "Sales Channel", "sales_channel"],
    "sku": ["SKU", "sku"], "category": ["Category", "category"], "size": ["Size", "size"],
    "quantity": ["Qty", "quantity"], "amount": ["Amount", "amount"],
    "ship_city": ["ship-city", "ship_city"], "ship_state": ["ship-state", "ship_state"],
    "b2b": ["B2B", "b2b"],
}
OUTPUT_COLUMNS = list(COLUMN_ALIASES)

def clean_sales(input_path: Path, output_dir: Path) -> dict:
    raw = pd.read_csv(input_path, low_memory=False)
    source_rows = len(raw)
    cleaned = pd.DataFrame(index=raw.index)
    missing_columns = []
    for target, aliases in COLUMN_ALIASES.items():
        source = next((name for name in aliases if name in raw.columns), None)
        if source is None:
            missing_columns.append(target)
            cleaned[target] = pd.NA
        else:
            cleaned[target] = raw[source]
    text_columns = ["order_id", "status", "sales_channel", "sku", "category", "size", "ship_city", "ship_state", "b2b"]
    for column in text_columns:
        cleaned[column] = cleaned[column].astype("string").str.strip().replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})
    original_date = cleaned["order_date"]
    dates = pd.to_datetime(original_date, errors="coerce")
    invalid_dates = int(original_date.notna().sum() - dates.notna().sum())
    cleaned["order_date"] = dates.dt.strftime("%Y-%m-%d")
    invalid_values = {"order_date": invalid_dates}
    for column in ["quantity", "amount"]:
        original = cleaned[column]
        normalized = original.astype("string").str.replace(",", "", regex=False).str.strip()
        values = pd.to_numeric(normalized, errors="coerce")
        invalid_values[column] = int(original.notna().sum() - values.notna().sum())
        cleaned[column] = values
    cleaned["quantity"] = cleaned["quantity"].round().astype("Int64")
    cleaned["amount"] = cleaned["amount"].round(2).astype("Float64")
    duplicate_rows = int(cleaned.duplicated().sum())
    cleaned = cleaned.drop_duplicates().reset_index(drop=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_csv = output_dir / "amazon_sales_cleaned.csv"
    output_json = output_dir / "quality_report.json"
    cleaned[OUTPUT_COLUMNS].to_csv(output_csv, index=False, encoding="utf-8-sig")
    null_counts = {column: int(cleaned[column].isna().sum()) for column in OUTPUT_COLUMNS if cleaned[column].isna().any()}
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(), "input_file": str(input_path), "output_file": str(output_csv),
        "source_rows": source_rows, "output_rows": len(cleaned), "removed_duplicate_rows": duplicate_rows,
        "missing_source_columns": missing_columns, "invalid_values": invalid_values, "null_counts_after_cleaning": null_counts,
        "cancelled_rows_retained": int(cleaned["status"].fillna("").eq("Cancelled").sum()), "columns": OUTPUT_COLUMNS,
        "rules": ["统一字段名", "文本去首尾空格且空字符串转 null", "日期转 YYYY-MM-DD", "数量转整数、金额转两位小数", "仅删除完全重复行，保留取消订单和多商品订单"],
    }
    output_json.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report

def main() -> None:
    parser = argparse.ArgumentParser(description="清洗 Amazon 销售 CSV 并生成质量报告")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    args = parser.parse_args()
    print(json.dumps(clean_sales(args.input, args.output_dir), ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
