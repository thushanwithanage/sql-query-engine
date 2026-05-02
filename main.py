from lineage import extract_columns_with_tables

sql = """
    SELECT a
    FROM schema1.table1
    """

results = extract_columns_with_tables(sql)

print(results)