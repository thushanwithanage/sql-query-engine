from lineage import extract_columns_with_tables

sql = """
SELECT outer_sub.*
FROM (
    SELECT inner_sub.*
    FROM (
        SELECT *
        FROM table1
    ) inner_sub
) outer_sub
"""

results = extract_columns_with_tables(sql)

print(results)