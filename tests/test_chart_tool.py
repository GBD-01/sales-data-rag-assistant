from pathlib import Path

from tools import chart_tool


def test_creates_line_chart(
    tmp_path: Path,
    monkeypatch,
) -> None:
    monkeypatch.setattr(
        chart_tool,
        "OUTPUT_DIR",
        tmp_path,
    )

    rows = [
        {
            "order_month": "2022-04",
            "total_amount": 100,
        },
        {
            "order_month": "2022-05",
            "total_amount": 80,
        },
    ]

    result = chart_tool.create_chart(
        rows=rows,
        chart_type="line",
        x_field="order_month",
        y_field="total_amount",
        title="测试趋势图",
    )

    output_path = Path(result)

    assert output_path.exists()
    assert output_path.suffix == ".png"
    assert output_path.stat().st_size > 0