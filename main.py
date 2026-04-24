from lineage import extract_columns_with_tables

sql = """
SELECT *
FROM table1 t1
JOIN table2 t2 ON t1.id = t2.id
"""
#SELECT * FROM table1 t1

results = extract_columns_with_tables(sql)

print(results)