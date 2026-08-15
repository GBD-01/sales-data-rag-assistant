from pathlib import Path
from uuid import uuid4

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


OUTPUT_DIR = (
    Path(__file__).resolve().parent.parent
    / "output"
    / "charts"
)


def create_chart(
    rows: list[dict],
    chart_type: str,
    x_field: str,
    y_field: str,
    title: str,
) -> str:
    if not rows:
        raise ValueError("没有可用于绘图的数据")

    dataframe = pd.DataFrame(rows)

    if x_field not in dataframe.columns:
        raise ValueError(f"横轴字段不存在：{x_field}")

    if y_field not in dataframe.columns:
        raise ValueError(f"纵轴字段不存在：{y_field}")

    if chart_type not in {"bar", "line"}:
        raise ValueError("图表类型只支持 bar 或 line")

    # 防止一次绘制过多数据。
    dataframe = dataframe.head(100).copy()

    dataframe[y_field] = pd.to_numeric(
        dataframe[y_field],
        errors="coerce",
    )

    dataframe = dataframe.dropna(
        subset=[x_field, y_field]
    )

    if dataframe.empty:
        raise ValueError("绘图字段中没有有效数据")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_path = (
        OUTPUT_DIR
        / f"{uuid4().hex}.png"
    )

    # 优先使用 Windows 中文字体。
    plt.rcParams["font.sans-serif"] = [
        "Noto Sans CJK JP",
        "Microsoft YaHei",
        "SimHei",
        "Arial Unicode MS",
    ]
    plt.rcParams["axes.unicode_minus"] = False

    figure, axis = plt.subplots(
        figsize=(10, 6)
    )

    if chart_type == "bar":
        axis.bar(
            dataframe[x_field].astype(str),
            dataframe[y_field],
        )
    else:
        axis.plot(
            dataframe[x_field].astype(str),
            dataframe[y_field],
            marker="o",
        )

    axis.set_title(title)
    axis.set_xlabel(x_field)
    axis.set_ylabel(y_field)
    axis.tick_params(
        axis="x",
        rotation=45,
    )
    axis.grid(
        axis="y",
        linestyle="--",
        alpha=0.3,
    )

    figure.tight_layout()
    figure.savefig(
        output_path,
        dpi=150,
        bbox_inches="tight",
    )
    plt.close(figure)

    return str(output_path)
