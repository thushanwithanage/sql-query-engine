from lineage import extract_columns_with_tables

def simplify_output(results):
    return [{"column": r["column"], "table": r["table"]} for r in results]

def test_single_table():
    sql = "SELECT a, b FROM table1"

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table1"} in results
    assert len(results) == 2

def test_alias_handling():
    sql = "SELECT t.a, t.b FROM table1 t"

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table1"} in results
    assert len(results) == 2

def test_subquery_handling():
    sql = "SELECT sub.a, sub.b FROM (SELECT a, b FROM table1) sub"

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert results.count({"column": "a", "table": "table1"}) == 2
    assert {"column": "b", "table": "table1"} in results
    assert results.count({"column": "b", "table": "table1"}) == 2
    assert len(results) == 4

def test_nested_subquery_handling():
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
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert results.count({"column": "a", "table": "table1"}) == 3
    assert {"column": "b", "table": "table1"} in results
    assert results.count({"column": "b", "table": "table1"}) == 2
    assert {"column": "c", "table": "table1"} in results
    assert len(results) == 6

def test_multiple_tables():
    sql = """
    SELECT t1.a, t2.b 
    FROM table1 t1
    JOIN table2 t2 ON t1.rowid = t2.rid
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table2"} in results
    assert {"column": "rowid", "table": "table1"} in results
    assert {"column": "rid", "table": "table2"} in results
    assert len(results) == 4

def test_missing_alias():
    sql = """
    SELECT a
    FROM (SELECT a FROM table1)
    """
    
    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert results.count({"column": "a", "table": "table1"}) == 2
    assert len(results) == 2      

def test_join_with_subquery():
    sql = """
    SELECT t1.a, t2.b 
    FROM (
        SELECT rowid, a FROM table1
    ) t1
    JOIN table2 t2 ON t1.rowid = t2.rid
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert results.count({"column": "a", "table": "table1"}) == 2
    assert {"column": "b", "table": "table2"} in results
    assert {"column": "rowid", "table": "table1"} in results
    assert results.count({"column": "rowid", "table": "table1"}) == 2
    assert {"column": "rid", "table": "table2"} in results
    assert len(results) == 6

def test_column_ambiguity_handling():
    sql = """
    SELECT id
    FROM table1 t1
    JOIN table2 t2 ON t1.id = t2.id
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "id", "table": "table1"} in results
    assert {"column": "id", "table": "table2"} in results
    assert {'column': 'id', 'table': 'unknown'} in results
    assert len(results) == 3

def test_cte_handling():
    sql = """
    WITH cte1 AS (
        SELECT a, b FROM table1
    )
    SELECT a FROM cte1
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert results.count({"column": "a", "table": "table1"}) == 2
    assert {"column": "b", "table": "table1"} in results
    assert len(results) == 3