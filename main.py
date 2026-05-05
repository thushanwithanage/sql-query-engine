from lineage import extract_columns_with_tables

sql = """
    SELECT a 
    FROM (
        SELECT a, b 
        FROM (
            SELECT a, b, c FROM table1
        ) t1
    ) t2
    """

results = extract_columns_with_tables(sql)

print(results)