REVOKE ALL PRIVILEGES, GRANT OPTION
FROM 'rag_reader'@'%';

GRANT SELECT
ON sales_analysis.amazon_sales
TO 'rag_reader'@'%';

FLUSH PRIVILEGES;