from lineage import extract_columns_with_tables

sql = """
SELECT *
    FROM (
        SELECT a, b FROM table1
    ) sub
"""
#SELECT * FROM table1 t1

results = extract_columns_with_tables(sql)

print(results)