from lineage import extract_columns_with_tables

sql = """
    SELECT a
    FROM table1
    WHERE rid = (SELECT MAX(rowid) FROM table2)
    """

results = extract_columns_with_tables(sql)

print(results)