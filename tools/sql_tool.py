import os

import pymysql
from dotenv import load_dotenv

load_dotenv()


def execute_sql(sql: str) -> list[dict]:
    normalized_sql = sql.strip().rstrip(";")

    if not normalized_sql.lower().startswith("select"):
        raise ValueError("只允许执行 SELECT 查询")

    if ";" in normalized_sql:
        raise ValueError("不允许一次执行多条 SQL")

    connection = pymysql.connect(
        host=os.getenv("MYSQL_HOST"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE"),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )

    try:
        with connection.cursor() as cursor:
            cursor.execute(normalized_sql)
            return cursor.fetchall()
    finally:
        connection.close()


if __name__ == "__main__":
    rows = execute_sql(
        """
        SELECT category, SUM(amount) AS total_amount
        FROM amazon_sales
        WHERE status <> 'Cancelled'
        GROUP BY category
        ORDER BY total_amount DESC
        LIMIT 5
        """
    )

    for row in rows:
        print(row)