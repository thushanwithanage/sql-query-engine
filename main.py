from lineage import extract_columns_with_tables

#sql = "SELECT a, b FROM (SELECT a, b, c FROM table1) sub"

sql = """
WITH cte1 AS (
    SELECT a, b FROM table1
)
SELECT a FROM cte1
"""
#sql = "SELECT a, b FROM table1"
#sql = "SELECT t.a, t.b FROM table1 t"

results = extract_columns_with_tables(sql)

print(results)