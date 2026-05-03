from lineage import extract_columns_with_tables

sql = """
    INSERT INTO table2
    SELECT a, b FROM table1
    """

results = extract_columns_with_tables(sql)

print(results)