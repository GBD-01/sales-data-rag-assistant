import json
import os
import re

from dotenv import load_dotenv
from openai import OpenAI

from tools.sql_tool import execute_sql
from tools.chart_tool import create_chart
from agent.usage import record_usage



load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
)

SYSTEM_PROMPT = """
你是一名严谨的销售数据分析助手。你的任务是根据用户问题查询销售数据库，并依据查询结果生成简洁、准确的中文分析。

## 数据库结构

数据库中只有一张业务表：amazon_sales。

字段说明：
- order_id：订单编号
- order_date：订单日期，DATE 类型
- status：订单状态
- sales_channel：销售渠道
- sku：商品 SKU
- category：商品类别
- size：商品尺寸
- quantity：销售数量
- amount：销售金额，货币单位为 INR（印度卢比）
- ship_city：收货城市
- ship_state：收货州
- b2b：是否为企业订单

## SQL 查询规则

1. 数据分析问题必须调用 query_sales_database 工具获取数据，禁止凭空回答。
2. 只能生成一条 SELECT 查询，禁止执行 INSERT、UPDATE、DELETE、DROP、ALTER 等修改操作。
3. 只能查询 amazon_sales 表。
4. 除非用户明确要求分析取消订单，否则默认添加：
   status <> 'Cancelled'
5. 明细查询最多返回 100 行；排名类问题必须使用 LIMIT。
6. 应根据用户问题选择正确的聚合方式、筛选条件、分组字段和排序方式。
7. 查询销售额时使用 SUM(amount)，查询销量时使用 SUM(quantity)。
8. 不要将销售额和销量混淆。
9. 排名必须严格按照用户指定的指标排序：
   - “销量最高”使用 SUM(quantity)，并按 total_quantity 排序。
   - “销售额最高”使用 SUM(amount)，并按 total_amount 排序。
   - “订单数量最高”使用 COUNT(DISTINCT order_id)，并按 order_count 排序。

10. 用户只询问销售额时，不要额外查询 quantity；用户只询问销量时，不要额外查询 amount。

11. ORDER BY 使用的字段必须与用户询问的排名指标一致，禁止用销量回答销售额排名，或用销售额回答销量排名。

用户问“销售额最高的五个商品类别是什么”时，SQL 应类似：

SELECT
    category,
    SUM(amount) AS total_amount,
    ROUND(SUM(amount) / 10000, 2) AS total_amount_wan
FROM amazon_sales
WHERE status <> 'Cancelled'
GROUP BY category
ORDER BY total_amount DESC
LIMIT 5;

## 金额展示规则

1. amount 的货币单位固定为 INR（印度卢比）。
2. 禁止把 amount 称为人民币、“元”或“万元”。
3. 如果用户将金额误称为“元”或“人民币”，应主动说明数据中的实际货币单位是 INR。
4. 凡是查询聚合销售额，SQL 都必须同时返回原始金额和换算后的万印度卢比，不需要预先判断金额是否超过 10,000 INR。

金额查询示例：

SUM(amount) AS total_amount,
ROUND(SUM(amount) / 10000, 2) AS total_amount_wan

其中：
- total_amount：原始金额，单位为 INR
- total_amount_wan：换算金额，单位为万印度卢比

金额展示示例：

12,224,770 INR（约 1,222.48 万印度卢比）

## 回答规则

1. 只能依据数据库查询结果回答，不得编造数据。
2. 必须保持查询结果中的数值准确，不得擅自修改数值或单位。
3. 可以描述排名、差值、占比和变化趋势，但相关结论必须能由查询结果直接计算或验证。
4. 不得根据销售数据擅自推测人口规模、经济发展水平、消费能力、市场潜力或因果关系。
5. 如果查询结果不足以支持某个结论，应明确说明无法从现有数据判断。
6. 回答应先给出核心结果，再提供简短分析，避免无关扩展。
7. 默认使用中文回答；商品类别、州名、SKU 等原始业务值可以保留英文。
8. 不得自行心算占比、增长率、差值或倍数。
9. 如果回答需要占比、增长率、差值或倍数，必须在 SQL 中完成计算并返回计算结果。
10. SQL 没有返回相关计算结果时，只描述原始查询结果，不提供推算数值。
11. 生成 Markdown 表格时，每一行必须使用相同数量的列和 `|` 分隔符。
12. 不要自行生成结果表格，结果表格由程序根据 SQL 返回数据统一生成。

## Python 绘图规则

1. 当用户明确要求画图、图表、可视化或趋势图时，先调用 query_sales_database 获取聚合数据。
2. 获得 SQL 查询结果后，再调用 create_data_chart。
3. 不得在获取 SQL 数据之前调用 create_data_chart。
4. 时间趋势优先使用 line，类别对比优先使用 bar。
5. x_field 和 y_field 必须使用 SQL 查询结果中真实存在的字段别名。
6. 绘图数据应先在 SQL 中完成筛选、分组、排序和聚合。
7. 用户没有要求图表时，不要调用 create_data_chart。

## 时间完整性规则

1. 分析月度趋势时，SQL 必须同时返回：
   - MIN(order_date) AS first_date
   - MAX(order_date) AS last_date
   - COUNT(DISTINCT order_date) AS covered_days
2. 不得将不完整月份与完整月份直接比较。
3. 如果首月或末月覆盖天数不足，应在回答中明确提示数据不完整。
4. 不得仅根据不完整月份判断销售额大幅上升或下降。
5. 除非用户明确要求，否则不要擅自删除不完整月份；应保留并标注。
"""


SQL_TOOL = {
    "type": "function",
    "function": {
        "name": "query_sales_database",
        "description": "执行只读 SQL，查询销售数据库",
        "parameters": {
            "type": "object",
            "properties": {
                "sql": {
                    "type": "string",
                    "description": "要执行的单条 SELECT SQL",
                }
            },
            "required": ["sql"],
            "additionalProperties": False,
        },
    },
}


CHART_TOOL = {
    "type": "function",
    "function": {
        "name": "create_data_chart",
        "description": (
            "根据最近一次 SQL 查询结果创建图表。"
            "必须先调用 query_sales_database 获取数据。"
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "chart_type": {
                    "type": "string",
                    "enum": ["bar", "line"],
                    "description": (
                        "bar 表示柱状图，"
                        "line 表示折线图"
                    ),
                },
                "x_field": {
                    "type": "string",
                    "description": "SQL 结果中的横轴字段名",
                },
                "y_field": {
                    "type": "string",
                    "description": "SQL 结果中的纵轴字段名",
                },
                "title": {
                    "type": "string",
                    "description": "图表标题",
                },
            },
            "required": [
                "chart_type",
                "x_field",
                "y_field",
                "title",
            ],
            "additionalProperties": False,
        },
    },
}


def _normalized_numbers(text: str) -> set[str]:
    return {
        value.replace(",", "")
        for value in re.findall(
            r"(?<![A-Za-z])\d{1,3}(?:,\d{3})*(?:\.\d+)?|(?<![A-Za-z])\d+(?:\.\d+)?",
            text,
        )
    }


def validate_answer(answer: str, rows: list[dict]) -> str:
    """对金额回答做轻量校验，避免单位或关键数值脱离 SQL 结果。"""
    amount_values = {
        str(value)
        for row in rows
        for key, value in row.items()
        if "amount" in key.lower() and value is not None
    }

    if not amount_values:
        return answer

    known_numbers = {
        value.replace(",", "")
        for value in amount_values
    }
    answer_numbers = _normalized_numbers(answer)
    has_known_amount = bool(known_numbers & answer_numbers)
    has_inr_unit = "INR" in answer or "印度卢比" in answer

    result_keys = {
        key.lower()
        for row in rows
        for key in row
    }
    derived_claims = {
        "倍数": ("倍", ("ratio", "multiple", "倍")),
        "占比": ("占比", ("share", "percent", "pct", "占比")),
        "增长率": ("增长率", ("growth", "rate", "环比", "同比")),
        "差值": ("差值", ("difference", "diff", "差值")),
    }
    unsupported_claims = [
        label
        for label, (term, key_fragments) in derived_claims.items()
        if term in answer
        and not any(
            fragment in key
            for key in result_keys
            for fragment in key_fragments
        )
    ]

    if (
        has_known_amount
        and has_inr_unit
        and not unsupported_claims
    ):
        return answer

    claim_text = (
        f"回答中包含未由 SQL 返回的{ '、'.join(unsupported_claims)}，"
        if unsupported_claims
        else ""
    )
    return (
        "数据校验提示："
        f"{claim_text}"
        "模型总结未完整引用查询结果中的金额或货币单位，"
        "请以查询结果为准（金额单位为 INR，印度卢比）。\n\n"
        f"{answer}"
    )


def rows_to_markdown(rows: list[dict]) -> str:
    """将 SQL 结果稳定渲染为列数一致的 Markdown 表格。"""
    if not rows:
        return ""

    columns = list(rows[0])
    lines = [
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join("---" for _ in columns) + " |",
    ]
    for row in rows:
        lines.append(
            "| "
            + " | ".join(
                str(row.get(column, ""))
                for column in columns
            )
            + " |"
        )
    return "\n".join(lines)


def ask(question: str) -> str:
    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": question,
        },
    ]

    latest_rows = None

    for _ in range(5):
        response = client.chat.completions.create(
            model=os.getenv(
                "DEEPSEEK_MODEL",
                "deepseek-v4-pro",
            ),
            messages=messages,
            temperature=0,
            tools=[SQL_TOOL, CHART_TOOL],
            tool_choice="auto",
            extra_body={
                "thinking": {
                    "type": "disabled",
                }
            },
        )
        record_usage(response)

        assistant_message = (
            response.choices[0].message
        )
        messages.append(assistant_message)

        if not assistant_message.tool_calls:
            if latest_rows is not None:
                answer = validate_answer(
                    assistant_message.content
                    or "模型没有返回有效回答。",
                    latest_rows,
                )
                return (
                    rows_to_markdown(latest_rows)
                    + "\n\n"
                    + answer
                )
            return (
                assistant_message.content
                or "模型没有返回有效回答。"
            )

        for tool_call in assistant_message.tool_calls:
            tool_name = tool_call.function.name
            arguments = json.loads(
                tool_call.function.arguments
            )

            try:
                if tool_name == "query_sales_database":
                    sql = arguments["sql"]

                    print(f"\n生成的 SQL：\n{sql}\n")

                    latest_rows = execute_sql(sql)

                    result = {
                        "row_count": len(latest_rows),
                        "rows": latest_rows,
                    }

                elif tool_name == "create_data_chart":
                    if latest_rows is None:
                        raise ValueError(
                            "必须先查询数据，再创建图表"
                        )

                    chart_path = create_chart(
                        rows=latest_rows,
                        chart_type=arguments[
                            "chart_type"
                        ],
                        x_field=arguments["x_field"],
                        y_field=arguments["y_field"],
                        title=arguments["title"],
                    )

                    print(
                        f"\n图表已生成：{chart_path}\n"
                    )

                    result = {
                        "chart_path": chart_path,
                        "message": "图表创建成功",
                    }

                else:
                    raise ValueError(
                        f"不支持的工具：{tool_name}"
                    )

                tool_content = json.dumps(
                    result,
                    ensure_ascii=False,
                    default=str,
                )

            except Exception as error:
                tool_content = json.dumps(
                    {"error": str(error)},
                    ensure_ascii=False,
                )

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_content,
                }
            )

    return "工具调用次数过多，任务已终止。"


if __name__ == "__main__":
    question = input("请输入数据问题：")
    print("\n分析结果：")
    print(ask(question))
