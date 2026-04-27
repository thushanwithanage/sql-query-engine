from lineage import extract_columns_with_tables

#sql = """
#SELECT sub.*
  #  FROM (
  #      SELECT * FROM table1
 #   ) sub
#"""

sql = "SELECT t1.* FROM table1 t1"
results = extract_columns_with_tables(sql)

print(results)