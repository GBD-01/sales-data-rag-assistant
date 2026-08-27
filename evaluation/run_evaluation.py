import contextlib
import io
import json
import os
import re
import sys
import argparse
from decimal import Decimal, InvalidOperation
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
sys.path.insert(0, str(PROJECT_DIR))

from agent.router_agent import run
from agent.usage import get_usage, reset_usage


CASES_PATH = BASE_DIR / "cases.json"
RESULTS_PATH = BASE_DIR / "results.json"
REPORT_PATH = BASE_DIR / "report.md"


def aggregate_usage(usages: list[dict]) -> dict[str, int]:
    """汇总多次运行的模型调用统计。"""
    keys = ("calls", "prompt_tokens", "completion_tokens", "total_tokens", "missing_usage")
    return {key: sum(int(usage.get(key, 0)) for usage in usages) for key in keys}


def estimate_cost(usage: dict, input_price: float, output_price: float) -> float:
    """按每百万 token 单价估算成本。"""
    return (
        usage.get("prompt_tokens", 0) / 1_000_000 * input_price
        + usage.get("completion_tokens", 0) / 1_000_000 * output_price
    )


def normalize(text: str) -> str:
    return " ".join(text.lower().split())


def extract_sql(output: str) -> str:
    match = re.search(
        r"生成的 SQL：\s*(.*?)(?:\n\s*\n|$)",
        output,
        flags=re.DOTALL,
    )
    return match.group(1).strip() if match else ""


def answer_numbers(answer: str) -> list[str]:
    values = re.findall(
        r"\d{1,3}(?:,\d{3})*(?:\.\d+)?|\d+(?:\.\d+)?",
        answer,
    )
    normalized = []
    for value in values:
        try:
            normalized.append(str(Decimal(value.replace(",", "")).normalize()))
        except InvalidOperation:
            normalized.append(value.replace(",", ""))
    return normalized


def normalize_sql(sql: str) -> str:
    return re.sub(r"\s+", "", sql.lower().replace("`", "")).rstrip(";")


def sql_fingerprint(sql: str) -> str:
    """生成用于稳定性比较的 SQL 指纹，忽略 SELECT 字段顺序。"""
    normalized = normalize_sql(sql)
    if not normalized.startswith("select") or "from" not in normalized:
        return normalized
    select_body, remainder = normalized[6:].split("from", 1)
    expressions = []
    current = []
    depth = 0
    for char in select_body:
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        if char == "," and depth == 0:
            expressions.append("".join(current))
            current = []
        else:
            current.append(char)
    if current:
        expressions.append("".join(current))
    # 别名差异（如 order_month/month）不改变结果；结果行仍会单独比较。
    expressions = [re.sub(r"as[a-z_]\w*$", "", item) for item in expressions]
    # 分组结果未指定排序时，数据库返回顺序可能不同；结果行会单独比较。
    remainder = re.sub(r"orderby[a-z_]\w*", "", remainder)
    return "select" + ",".join(sorted(expressions)) + "from" + remainder


def answer_table(answer: str) -> list[str]:
    """提取回答中的首个 Markdown 表格，用于稳定性比较。"""
    lines = answer.splitlines()
    table_lines = []
    started = False
    for line in lines:
        if line.strip().startswith("|"):
            started = True
            table_lines.append(line.strip())
        elif started:
            break
    return table_lines


def table_fingerprint(answer: str) -> list[tuple[str, ...]]:
    """提取结果表的数据行，忽略表头别名、列顺序和格式差异。"""
    lines = answer_table(answer)
    if len(lines) < 3:
        return []
    rows = []
    for line in lines[2:]:
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        rows.append(tuple(sorted(cells)))
    return rows


def compare_stability(results: list[dict]) -> dict:
    """比较重复运行的路由、改写、等价 SQL 和实际结果表。"""
    if not results:
        return {"runs": 0, "passed": True, "differences": []}

    baseline = results[0]
    differences = []
    for index, result in enumerate(results[1:], start=2):
        for field in ("actual_route", "standalone_question"):
            if result[field] != baseline[field]:
                differences.append(f"第 {index} 次运行的 {field} 不一致")
        if sql_fingerprint(result["sql"]) != sql_fingerprint(baseline["sql"]):
            differences.append(f"第 {index} 次运行的 sql 不一致")
        if table_fingerprint(result["answer"]) != table_fingerprint(baseline["answer"]):
            differences.append(f"第 {index} 次运行的结果表不一致")

    return {
        "runs": len(results),
        "passed": not differences,
        "differences": differences,
    }


def check_case(case: dict) -> dict:
    reset_usage()
    captured = io.StringIO()
    try:
        with contextlib.redirect_stdout(captured):
            route, standalone, answer = run(
                case["question"],
                case.get("history", []),
            )
        error = ""
    except Exception as exc:
        route, standalone, answer = "error", "", ""
        error = str(exc)

    sql = extract_sql(captured.getvalue())
    usage = get_usage()
    normalized_sql = normalize(sql)
    checks = {
        "route": route == case["expected_route"],
        "standalone": (
            "expected_standalone" not in case
            or standalone == case["expected_standalone"]
        ),
        "sql_present": (
            route != "data" or bool(sql)
        ),
        "sql_required": all(
            normalize(item) in normalized_sql
            for item in case.get("sql_must_contain", [])
        ),
        "sql_forbidden": all(
            normalize(item) not in normalized_sql
            for item in case.get("sql_must_not_contain", [])
        ),
        "answer": bool(answer) and all(
            item in answer
            for item in case.get("answer_must_contain", [])
        ),
        "no_error": not error,
    }

    return {
        "id": case["id"],
        "question": case["question"],
        "expected_route": case["expected_route"],
        "actual_route": route,
        "standalone_question": standalone,
        "sql": sql,
        "answer": answer,
        "checks": checks,
        "passed": all(checks.values()),
        "error": error,
        "usage": usage,
    }


def write_report(
    results: list[dict],
    usage: dict[str, int],
    input_price: float,
    output_price: float,
    currency: str,
) -> None:
    passed = sum(result["passed"] for result in results)
    lines = [
        "# 问答评测报告",
        "",
        f"- 执行时间：{datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"- 案例总数：{len(results)}",
        f"- 通过：{passed}",
        f"- 未通过：{len(results) - passed}",
        f"- 模型调用次数：{usage['calls']}",
        f"- Prompt tokens：{usage['prompt_tokens']}",
        f"- Completion tokens：{usage['completion_tokens']}",
        f"- 总 tokens：{usage['total_tokens']}",
        f"- 输入单价（每百万 tokens）：{input_price:g} {currency}",
        f"- 输出单价（每百万 tokens）：{output_price:g} {currency}",
        f"- 估算成本：{estimate_cost(usage, input_price, output_price):.6f} {currency}",
        f"- 未返回 usage 的调用：{usage['missing_usage']}",
        "",
        "| ID | 问题 | 预期路由 | 实际路由 | 路由 | SQL | 结果 | 稳定性 | Tokens | 总体 |",
        "|---|---|---|---|---|---|---|---|---:|---|",
    ]

    for result in results:
        checks = result["checks"]
        sql_ok = (
            checks["sql_present"]
            and checks["sql_required"]
            and checks["sql_forbidden"]
        )
        result_ok = checks["answer"] and checks["no_error"]
        stability_ok = result.get("stability", {}).get("passed", True)
        question = result["question"].replace("|", "\\|")
        lines.append(
            f"| {result['id']} | {question} | "
            f"{result['expected_route']} | {result['actual_route']} | "
            f"{'✅' if checks['route'] else '❌'} | "
            f"{'✅' if sql_ok else '❌'} | "
            f"{'✅' if result_ok else '❌'} | "
            f"{'✅' if stability_ok else '❌'} | "
            f"{result.get('usage', {}).get('total_tokens', 0)} | "
            f"{'✅' if result['passed'] else '❌'} |"
        )

    lines.extend(["", "## 详细记录", ""])
    for result in results:
        lines.extend(
            [
                f"### {result['id']} — {'通过' if result['passed'] else '未通过'}",
                "",
                f"- 问题：{result['question']}",
                f"- 独立问题：{result['standalone_question']}",
                f"- 路由：{result['actual_route']}",
                f"- 错误：{result['error'] or '无'}",
                f"- 稳定性：{result.get('stability', {})}",
                f"- Token 使用：{result.get('usage', {})}",
                "",
                "```sql",
                result["sql"] or "-- 此路由不应生成 SQL",
                "```",
                "",
                "**回答摘要**",
                "",
                result["answer"][:800] or "（无回答）",
                "",
            ]
        )

    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--stability-runs",
        type=int,
        default=1,
        help="每个案例重复运行次数；建议使用 3",
    )
    parser.add_argument(
        "--input-price",
        type=float,
        default=float(os.getenv("TOKEN_INPUT_PRICE_PER_MILLION", "0")),
        help="输入 token 单价（每百万 tokens）",
    )
    parser.add_argument(
        "--output-price",
        type=float,
        default=float(os.getenv("TOKEN_OUTPUT_PRICE_PER_MILLION", "0")),
        help="输出 token 单价（每百万 tokens）",
    )
    parser.add_argument(
        "--currency",
        default=os.getenv("TOKEN_PRICE_CURRENCY", "USD"),
        help="价格币种标签，默认 USD",
    )
    args = parser.parse_args()
    if args.stability_runs < 1:
        parser.error("--stability-runs 必须大于等于 1")

    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    results = []
    for index, case in enumerate(cases, start=1):
        print(f"[{index}/{len(cases)}] {case['id']} {case['question']}")
        result = check_case(case)
        stability_results = [result]
        for _ in range(args.stability_runs - 1):
            stability_results.append(check_case(case))
        result["stability"] = compare_stability(stability_results)
        result["usage"] = aggregate_usage(
            [item.get("usage", {}) for item in stability_results]
        )
        result["estimated_cost"] = estimate_cost(
            result["usage"], args.input_price, args.output_price
        )
        result["passed"] = result["passed"] and result["stability"]["passed"]
        results.append(result)
        print("PASS" if result["passed"] else "FAIL")

    RESULTS_PATH.write_text(
        json.dumps(results, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    total_usage = aggregate_usage([result.get("usage", {}) for result in results])
    write_report(
        results,
        total_usage,
        args.input_price,
        args.output_price,
        args.currency,
    )
    passed = sum(result["passed"] for result in results)
    print(f"完成：{passed}/{len(results)} 通过")
    print(f"报告：{REPORT_PATH}")
    print(
        f"Token：{total_usage['total_tokens']}（输入 {total_usage['prompt_tokens']}，"
        f"输出 {total_usage['completion_tokens']}），估算成本："
        f"{estimate_cost(total_usage, args.input_price, args.output_price):.6f} {args.currency}"
    )


if __name__ == "__main__":
    main()
