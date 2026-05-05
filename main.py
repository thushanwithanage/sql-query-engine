from lineage import extract_columns_with_tables

sql = """
    SELECT a
    FROM table1 t1
    WHERE EXISTS (
        SELECT b FROM table2 t2 WHERE t2.rowid = t1.rid
    )
    """

results = extract_columns_with_tables(sql)

print(results)