import pytest

from tools.sql_tool import execute_sql


def test_rejects_update() -> None:
    with pytest.raises(ValueError):
        execute_sql(
            "UPDATE amazon_sales SET amount = 0"
        )


def test_rejects_delete() -> None:
    with pytest.raises(ValueError):
        execute_sql(
            "DELETE FROM amazon_sales"
        )


def test_rejects_multiple_statements() -> None:
    with pytest.raises(ValueError):
        execute_sql(
            "SELECT * FROM amazon_sales; "
            "SELECT * FROM amazon_sales"
        )