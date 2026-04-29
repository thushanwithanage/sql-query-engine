from lineage import extract_columns_with_tables

sql = """
    WITH cte1 AS (
        SELECT a, b, c FROM table1
    ),
    cte2 AS (
        SELECT a, b FROM cte1
    )
    SELECT a FROM cte2
    """

results = extract_columns_with_tables(sql)

print(results)