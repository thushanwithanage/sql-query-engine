from lineage import extract_columns_with_tables

sql = """
    SELECT sub.*
    FROM (
        SELECT a FROM table1
        UNION
        SELECT b FROM table2
    ) sub
    """

results = extract_columns_with_tables(sql)

print(results)