import contextlib
import io
import json
import re
import sys
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
sys.path.insert(0, str(PROJECT_DIR))

from agent.router_agent import run


CASES_PATH = BASE_DIR / "cases.json"
RESULTS_PATH = BASE_DIR / "results.json"
REPORT_PATH = BASE_DIR / "report.md"


def normalize(text: str) -> str:
    return " ".join(text.lower().split())


def extract_sql(output: str) -> str:
    match = re.search(
        r"生成的 SQL：\s*(.*?)(?:\n\s*\n|$)",
        output,
        flags=re.DOTALL,
    )
    return match.group(1).strip() if match else ""


def check_case(case: dict) -> dict:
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
    }


def write_report(results: list[dict]) -> None:
    passed = sum(result["passed"] for result in results)
    lines = [
        "# 问答评测报告",
        "",
        f"- 执行时间：{datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"- 案例总数：{len(results)}",
        f"- 通过：{passed}",
        f"- 未通过：{len(results) - passed}",
        "",
        "| ID | 问题 | 预期路由 | 实际路由 | 路由 | SQL | 结果 | 总体 |",
        "|---|---|---|---|---|---|---|---|",
    ]

    for result in results:
        checks = result["checks"]
        sql_ok = (
            checks["sql_present"]
            and checks["sql_required"]
            and checks["sql_forbidden"]
        )
        result_ok = checks["answer"] and checks["no_error"]
        question = result["question"].replace("|", "\\|")
        lines.append(
            f"| {result['id']} | {question} | "
            f"{result['expected_route']} | {result['actual_route']} | "
            f"{'✅' if checks['route'] else '❌'} | "
            f"{'✅' if sql_ok else '❌'} | "
            f"{'✅' if result_ok else '❌'} | "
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
    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    results = []
    for index, case in enumerate(cases, start=1):
        print(f"[{index}/{len(cases)}] {case['id']} {case['question']}")
        result = check_case(case)
        results.append(result)
        print("PASS" if result["passed"] else "FAIL")

    RESULTS_PATH.write_text(
        json.dumps(results, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    write_report(results)
    passed = sum(result["passed"] for result in results)
    print(f"完成：{passed}/{len(results)} 通过")
    print(f"报告：{REPORT_PATH}")


if __name__ == "__main__":
    main()
