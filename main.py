from lineage import extract_columns_with_tables

sql = """
SELECT sub.a, sub.b
FROM (
    SELECT *
    FROM table1
) sub
"""

results = extract_columns_with_tables(sql)

print(results)