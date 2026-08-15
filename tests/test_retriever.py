from rag.retriever import BusinessRetriever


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