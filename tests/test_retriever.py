from rag.retriever import BusinessRetriever
from agent.router_agent import validate_rewrite
from agent.data_agent import rows_to_markdown, validate_answer
from evaluation.run_evaluation import answer_table, compare_stability


def test_retrieves_sales_definition() -> None:
    retriever = BusinessRetriever()

    results = retriever.search(
        "销售额是如何定义的？",
        top_k=3,
    )

    assert results
    assert any(
        "amount" in result["content"]
        for result in results
    )


def test_retrieves_currency_rule() -> None:
    retriever = BusinessRetriever()

    results = retriever.search(
        "数据中的金额是什么货币？",
        top_k=3,
    )

    assert results
    assert any(
        "INR" in result["content"]
        for result in results
    )


def test_rejects_low_relevance_question() -> None:
    retriever = BusinessRetriever()

    results = retriever.search(
        "公司员工人数是多少？",
        top_k=3,
    )

    assert results == []


def test_retrieval_order_is_stable() -> None:
    retriever = BusinessRetriever()
    query = "销售额最高的商品类别是什么？"

    first = retriever.search(query, top_k=3)
    second = retriever.search(query, top_k=3)

    assert first == second


def test_rewrite_validation_preserves_latest_metric() -> None:
    assert validate_rewrite(
        "那按销售额呢？",
        "销售额最高的五个商品类别是什么？",
    )
    assert not validate_rewrite(
        "那按销售额呢？",
        "销量最高的五个商品类别是什么？",
    )


def test_rewrite_validation_preserves_quantity_limit() -> None:
    assert validate_rewrite(
        "销售额最高的前五个类别？",
        "销售额最高的前五个商品类别是什么？",
    )
    assert not validate_rewrite(
        "销售额最高的前五个类别？",
        "销售额最高的商品类别是什么？",
    )


def test_answer_validation_accepts_sql_amount_and_unit() -> None:
    rows = [{"total_amount": 35731673, "total_amount_wan": 3573.17}]

    answer = validate_answer(
        "Set 销售额为 35,731,673 INR（约 3,573.17 万印度卢比）。",
        rows,
    )

    assert "数据校验提示" not in answer


def test_answer_validation_flags_unverified_amount() -> None:
    rows = [{"total_amount": 35731673, "total_amount_wan": 3573.17}]

    answer = validate_answer(
        "Set 销售额为 99,999 元。",
        rows,
    )

    assert "数据校验提示" in answer


def test_answer_validation_flags_unsupported_derived_claim() -> None:
    rows = [{"total_amount": 35731673}]

    answer = validate_answer(
        "Set 的销售额约为 kurta 的 1.8 倍。",
        rows,
    )

    assert "未由 SQL 返回的倍数" in answer


def test_answer_validation_accepts_sql_derived_claim() -> None:
    rows = [{"total_amount": 35731673, "ratio": 1.8}]

    answer = validate_answer(
        "Set 的销售额约为 kurta 的 1.8 倍，金额为 35,731,673 INR。",
        rows,
    )

    assert "数据校验提示" not in answer


def test_rows_to_markdown_has_consistent_columns() -> None:
    table = rows_to_markdown([
        {"category": "Set", "total_amount": 100},
        {"category": "Top", "total_amount": 50},
    ])
    lines = table.splitlines()

    assert all(line.count("|") == 3 for line in lines)
    assert "| category | total_amount |" in table


def test_stability_comparison_detects_sql_difference() -> None:
    base = {
        "actual_route": "data",
        "standalone_question": "销售额最高的类别是什么？",
        "sql": "SELECT SUM(amount) AS total_amount FROM amazon_sales",
        "answer": "总额为 100 INR。",
    }
    changed = {**base, "sql": "SELECT SUM(quantity) AS total_quantity FROM amazon_sales"}

    result = compare_stability([base, changed])

    assert result["passed"] is False
    assert any("sql" in item for item in result["differences"])


def test_stability_comparison_ignores_analysis_wording() -> None:
    base = {
        "actual_route": "data",
        "standalone_question": "销售额最高的类别是什么？",
        "sql": "SELECT  SUM(amount)\nFROM amazon_sales",
        "answer": "| category | total_amount |\n| --- | --- |\n| Set | 100 |\n\nSet 排名第一。",
    }
    changed = {**base, "sql": "SELECT SUM(amount) FROM amazon_sales", "answer": "| category | total_amount |\n| --- | --- |\n| Set | 100 |\n\nSet 位列第一。"}

    assert answer_table(base["answer"]) == answer_table(changed["answer"])
    assert compare_stability([base, changed])["passed"]
