import json
import pandas as pd
from data.clean_sales import clean_sales

def test_clean_sales_is_repeatable_and_reports_quality(tmp_path):
    source = tmp_path / "source.csv"
    frame = pd.DataFrame([
        {"Order ID": " A-1 ", "Date": "04-30-22", "Status": "Shipped", "Qty": 2, "Amount": "1,234.50", "Category": "Set"},
        {"Order ID": " A-1 ", "Date": "04-30-22", "Status": "Shipped", "Qty": 2, "Amount": "1,234.50", "Category": "Set"},
        {"Order ID": "A-2", "Date": "bad-date", "Status": "Cancelled", "Qty": None, "Amount": "bad", "Category": "kurta"},
    ])
    frame.to_csv(source, index=False)
    output = tmp_path / "cleaned"
    first = clean_sales(source, output)
    first_csv = pd.read_csv(output / "amazon_sales_cleaned.csv")
    second = clean_sales(source, output)
    second_csv = pd.read_csv(output / "amazon_sales_cleaned.csv")
    assert first["source_rows"] == 3
    assert first["output_rows"] == 2
    assert first["removed_duplicate_rows"] == 1
    assert first["invalid_values"]["order_date"] == 1
    assert first["invalid_values"]["amount"] == 1
    assert first["cancelled_rows_retained"] == 1
    pd.testing.assert_frame_equal(first_csv, second_csv)
    assert json.loads((output / "quality_report.json").read_text(encoding="utf-8"))["output_rows"] == 2

