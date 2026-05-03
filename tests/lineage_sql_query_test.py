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

def test_single_table_with_select_all():
    sql = "SELECT * FROM table1"

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "*", "table": "table1"} in results
    assert len(results) == 1

def test_single_table_with_select_all_alias_handling():
    sql = "SELECT t1.* FROM table1 t1"

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "*", "table": "table1"} in results
    assert len(results) == 1

def test_two_tables_with_select_all():
    sql = "SELECT * FROM table1 t1 JOIN table2 t2 ON t1.id = t2.id"

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "*", "table": "table1"} in results
    assert {"column": "*", "table": "table2"} in results
    assert {"column": "id", "table": "table1"} in results
    assert {"column": "id", "table": "table2"} in results
    assert len(results) == 4

def test_two_tables_with_select_all_on_single_table():
    sql = "SELECT t1.* FROM table1 t1 JOIN table2 t2 ON t1.id = t2.id"

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "*", "table": "table1"} in results
    assert {"column": "id", "table": "table1"} in results
    assert {"column": "id", "table": "table2"} in results
    assert len(results) == 3

def test_subquery_handling():
    sql = "SELECT sub.a, sub.b FROM (SELECT a, b FROM table1) sub"

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert results.count({"column": "a", "table": "table1"}) == 2
    assert {"column": "b", "table": "table1"} in results
    assert results.count({"column": "b", "table": "table1"}) == 2
    assert len(results) == 4

def test_two_nested_subquery_handling():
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

def test_three_nested_subquery_handling():
    sql = """
    SELECT a
    FROM (
        SELECT a, b
        FROM (
            SELECT a, b, c
            FROM (
                SELECT a, b, c, d FROM table1
            ) t1
        ) t2
    ) t3;
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert results.count({"column": "a", "table": "table1"}) == 4
    assert {"column": "b", "table": "table1"} in results
    assert results.count({"column": "b", "table": "table1"}) == 3
    assert {"column": "c", "table": "table1"} in results
    assert results.count({"column": "c", "table": "table1"}) == 2
    assert {"column": "d", "table": "table1"} in results
    assert len(results) == 10

def test_multiple_tables_join():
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

def test_nested_subquery_with_join():
    sql = """
    SELECT x.b, y.d 
    FROM (
        SELECT a, b FROM table1
    ) x
    JOIN (
        SELECT c, d FROM table2
    ) y ON x.a = y.c
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert results.count({"column": "a", "table": "table1"}) == 2
    assert {"column": "b", "table": "table1"} in results
    assert results.count({"column": "b", "table": "table1"}) == 2
    assert {"column": "c", "table": "table2"} in results
    assert results.count({"column": "c", "table": "table2"}) == 2
    assert {"column": "d", "table": "table2"} in results
    assert results.count({"column": "d", "table": "table2"}) == 2
    assert len(results) == 8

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

def test_two_nested_cte_handling():
    sql = """
    WITH cte1 AS (
        SELECT a, b, c FROM table1
    ),
    cte2 AS (
        SELECT a, b FROM cte1
    )
    SELECT a FROM cte2
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert results.count({"column": "a", "table": "table1"}) == 3
    assert {"column": "b", "table": "table1"} in results
    assert results.count({"column": "b", "table": "table1"}) == 2
    assert {"column": "c", "table": "table1"} in results
    assert len(results) == 6

def test_three_nested_cte_handling():
    sql = """
    WITH cte1 AS (
        SELECT a, b, c, d FROM table1
    ),
    cte2 AS (
        SELECT a, b, c FROM cte1
    ),
    cte3 AS (
        SELECT a, b FROM cte2
    )
    SELECT a FROM cte3;
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert results.count({"column": "a", "table": "table1"}) == 4
    assert {"column": "b", "table": "table1"} in results
    assert results.count({"column": "b", "table": "table1"}) == 3
    assert {"column": "c", "table": "table1"} in results
    assert results.count({"column": "c", "table": "table1"}) == 2
    assert {"column": "d", "table": "table1"} in results
    assert len(results) == 10

def test_correlated_subquery():
    sql = """
    SELECT a
    FROM table1 t1
    WHERE EXISTS (
        SELECT 1 FROM table2 t2 WHERE t2.id = t1.id
    )
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "id", "table": "table1"} in results
    assert {"column": "id", "table": "table2"} in results

def test_subquery_with_select_all():
    sql = """
    SELECT *
    FROM (
        SELECT * FROM table1
    ) sub
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "*", "table": "table1"} in results
    #assert results.count({"column": "*", "table": "table1"}) == 2

def test_subquery_with_select_all_and_alias():
    sql = """
    SELECT sub.*
    FROM (
        SELECT * FROM table1
    ) sub
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "*", "table": "table1"} in results
    assert {"column": "*", "table": "sub"} not in results

def test_subquery_outer_select_all_inner_explicit_columns():
    sql = """
    SELECT *
    FROM (
        SELECT a, b FROM table1
    ) sub
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table1"} in results
    assert {"column": "*", "table": "table1"} not in results
    assert len(results) == 2

def test_subquery_outer_select_all_inner_explicit_columns_alias_handling():
    sql = """
    SELECT sub.*
    FROM (
        SELECT a, b FROM table1
    ) sub
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table1"} in results
    assert {"column": "*", "table": "table1"} not in results
    assert {"column": "*", "table": "sub"} not in results
    assert len(results) == 2

def test_subquery_with_join_inner_and_outer_select_all():
    sql = """
    SELECT *
    FROM (
        SELECT *
        FROM table1 t1
        JOIN table2 t2 ON t1.id = t2.id
    ) sub
    """
    
    results = extract_columns_with_tables(sql)
    results = simplify_output(results)      

    assert {"column": "*", "table": "table1"} in results
    assert {"column": "*", "table": "table2"} in results
    assert {"column": "id", "table": "table1"} in results   
    assert {"column": "id", "table": "table2"} in results
    assert {"column": "*", "table": "sub"} not in results
    assert len(results) == 4

def test_subquery_with_join_inner_and_outer_select_all_alias_handling():
    sql = """
    SELECT sub.*
    FROM (
        SELECT *
        FROM table1 t1
        JOIN table2 t2 ON t1.id = t2.id
    ) sub
    """
    
    results = extract_columns_with_tables(sql)
    results = simplify_output(results)      

    assert {"column": "*", "table": "table1"} in results
    assert {"column": "*", "table": "table2"} in results
    assert {"column": "id", "table": "table1"} in results   
    assert {"column": "id", "table": "table2"} in results
    assert {"column": "*", "table": "sub"} not in results
    assert len(results) == 4

def test_subquery_select_all_with_mixed_inner_columns():
    sql = """
    SELECT *
    FROM (
        SELECT t1.*, t2.value
        FROM table1 t1
        JOIN table2 t2 ON t1.id = t2.id
    ) sub
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)  

    assert {"column": "*", "table": "table1"} in results
    assert {"column": "value", "table": "table2"} in results
    assert {"column": "id", "table": "table1"} in results   
    assert {"column": "id", "table": "table2"} in results
    assert {"column": "*", "table": "table2"} not in results
    assert {"column": "*", "table": "sub"} not in results
    assert len(results) == 4

def test_subquery_select_all_with_mixed_inner_columns_alias_handling():
    sql = """
    SELECT sub.*
    FROM (
        SELECT t1.*, t2.value
        FROM table1 t1
        JOIN table2 t2 ON t1.id = t2.id
    ) sub
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)  

    assert {"column": "*", "table": "table1"} in results
    assert {"column": "value", "table": "table2"} in results
    assert {"column": "id", "table": "table1"} in results   
    assert {"column": "id", "table": "table2"} in results
    assert {"column": "*", "table": "table2"} not in results
    assert {"column": "*", "table": "sub"} not in results
    assert len(results) == 4

def test_exists_subquery_select_all_with_correlation():
    sql = """
    SELECT *
    FROM table1 t1
    WHERE EXISTS (
        SELECT *
        FROM table2 t2
        WHERE t2.id = t1.id
    )
    """

    results = extract_columns_with_tables(sql)  
    results = simplify_output(results)

    assert {"column": "*", "table": "table1"} in results
    assert {"column": "*", "table": "table2"} in results
    assert {"column": "id", "table": "table1"} in results
    assert {"column": "id", "table": "table2"} in results 

def test_subquery_inner_select_all_outer_explicit_columns():
    sql = """
    SELECT a, b
    FROM (
        SELECT *
        FROM table1
    ) sub
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table1"} in results
    assert {"column": "*", "table": "table1"} in results
    assert {"column": "*", "table": "sub"} not in results
    assert len(results) == 3    

def test_subquery_inner_select_all_outer_explicit_columns_alias_handling():
    sql = """
    SELECT sub.a, sub.b
    FROM (
        SELECT *
        FROM table1
    ) sub
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table1"} in results
    assert {"column": "*", "table": "table1"} in results
    assert {"column": "*", "table": "sub"} not in results
    assert len(results) == 3  

def test_select_all_with_explicit_column_same_scope():
    sql = """
    SELECT *, a
    FROM table1 t1
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "*", "table": "table1"} in results
    assert {"column": "a", "table": "table1"} in results
    assert len(results) == 2    

def test_select_all_with_explicit_column_same_table_alias():
    sql = """
    SELECT t1.*, t1.a
    FROM table1 t1
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "*", "table": "table1"} in results
    assert {"column": "a", "table": "table1"} in results
    assert len(results) == 2

def test_multi_level_subquery_select_all_propagation():
    sql = """
    SELECT *
    FROM (
        SELECT *
        FROM (
            SELECT *
            FROM table1
        ) inner_sub
    ) outer_sub
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "*", "table": "table1"} in results
    assert {"column": "*", "table": "inner_sub"} not in results
    assert {"column": "*", "table": "outer_sub"} not in results
    assert len(results) == 1    

def test_multi_level_subquery_select_all_propagation_with_alias():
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
    results = simplify_output(results)

    assert {"column": "*", "table": "table1"} in results
    assert {"column": "*", "table": "inner_sub"} not in results
    assert {"column": "*", "table": "outer_sub"} not in results
    assert len(results) == 1    

def test_nested_subquery_alias_select_all_propagation_with_explicit_base_columns():
    sql = """
    SELECT *
    FROM (
        SELECT *
        FROM (
            SELECT a, b
            FROM table1
        ) inner_sub
    ) outer_sub
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table1"} in results
    assert {"column": "*", "table": "table1"} not in results
    assert {"column": "*", "table": "inner_sub"} not in results
    assert {"column": "*", "table": "outer_sub"} not in results
    assert len(results) == 2

def test_nested_subquery_select_all_outer_with_inner_explicit_columns():
    sql = """
    SELECT *
    FROM (
        SELECT a, b
        FROM (
            SELECT *
            FROM table1
        ) inner_sub
    ) outer_sub
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table1"} in results
    assert {"column": "*", "table": "table1"} in results
    assert {"column": "*", "table": "inner_sub"} not in results
    assert {"column": "*", "table": "outer_sub"} not in results
    assert len(results) == 3

def test_exists_subquery_select_all_with_alias_shadowing():
    sql = """
    SELECT *
    FROM table1 t1
    WHERE EXISTS (
        SELECT *
        FROM table2 t1
    )
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)          

    assert {"column": "*", "table": "table1"} in results
    assert {"column": "*", "table": "table2"} in results
    assert len(results) == 2

def test_basic_aggregation():
    sql = """
    SELECT COUNT(*), SUM(a)
    FROM table1
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert len(results) == 1

def test_basic_group_by():
    sql = """
    SELECT a, COUNT(*)
    FROM table1
    GROUP BY a
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert len(results) == 1

def test_group_by_multiple_columns():
    sql = """
    SELECT a, b, COUNT(*)
    FROM table1
    GROUP BY c
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table1"} in results
    assert {"column": "c", "table": "table1"} in results
    assert len(results) == 3

def test_group_by_with_having():
    sql = """
    SELECT a, COUNT(*)
    FROM table1
    GROUP BY b
    HAVING COUNT(*) > 1
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table1"} in results
    assert len(results) == 2

def test_expression_addition():
    sql = """
    SELECT a + b AS total
    FROM table1
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table1"} in results
    assert len(results) == 2

def test_expression_multiple_columns():
    sql = """
    SELECT a + b, c * d
    FROM table1
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table1"} in results
    assert {"column": "c", "table": "table1"} in results
    assert {"column": "d", "table": "table1"} in results
    assert len(results) == 4

def test_case_statement():
    sql = """
    SELECT CASE WHEN a > 10 THEN b ELSE c END
    FROM table1
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table1"} in results
    assert {"column": "c", "table": "table1"} in results
    assert len(results) == 3

def test_nested_functions():
    sql = """
    SELECT COALESCE(a, b), UPPER(c)
    FROM table1
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table1"} in results
    assert {"column": "c", "table": "table1"} in results
    assert len(results) == 3

def test_window_function_row_number():
    sql = """
    SELECT a, ROW_NUMBER() OVER (PARTITION BY b ORDER BY c)
    FROM table1
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table1"} in results
    assert {"column": "c", "table": "table1"} in results
    assert len(results) == 3

def test_window_function_with_partition_only():
    sql = """
    SELECT a, SUM(b) OVER (PARTITION BY c)
    FROM table1
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table1"} in results
    assert {"column": "c", "table": "table1"} in results
    assert len(results) == 3

def test_window_function_multiple():
    sql = """
    SELECT 
        a,
        ROW_NUMBER() OVER (PARTITION BY b),
        RANK() OVER (ORDER BY c)
    FROM table1
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table1"} in results
    assert {"column": "c", "table": "table1"} in results
    assert len(results) == 3

def test_basic_union():
    sql = """
    SELECT a FROM table1
    UNION
    SELECT a FROM table2
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "a", "table": "table2"} in results
    assert len(results) == 2

def test_union_all():
    sql = """
    SELECT a FROM table1
    UNION ALL
    SELECT a FROM table2
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "a", "table": "table2"} in results
    assert len(results) == 2

def test_union_with_different_columns():
    sql = """
    SELECT a, b FROM table1
    UNION
    SELECT c, d FROM table2
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table1"} in results
    assert {"column": "c", "table": "table2"} in results
    assert {"column": "d", "table": "table2"} in results
    assert len(results) == 4

def test_union_with_subqueries():
    sql = """
    SELECT a FROM (
        SELECT a FROM table1
    ) t1
    UNION
    SELECT b FROM (
        SELECT b FROM table2
    ) t2
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert results.count({"column": "a", "table": "table1"}) == 2
    assert {"column": "b", "table": "table2"} in results
    assert results.count({"column": "b", "table": "table2"}) == 2
    assert len(results) == 4

def test_left_join():
    sql = """
    SELECT t1.a, t2.b
    FROM table1 t1
    LEFT JOIN table2 t2 ON t1.rid = t2.rowid
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table2"} in results
    assert {"column": "rid", "table": "table1"} in results
    assert {"column": "rowid", "table": "table2"} in results
    assert len(results) == 4

def test_right_join():
    sql = """
    SELECT t1.a, t2.b
    FROM table1 t1
    RIGHT JOIN table2 t2 ON t1.rid = t2.rowid
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table2"} in results
    assert {"column": "rid", "table": "table1"} in results
    assert {"column": "rowid", "table": "table2"} in results
    assert len(results) == 4

def test_full_outer_join():
    sql = """
    SELECT t1.a, t2.b
    FROM table1 t1
    FULL OUTER JOIN table2 t2 ON t1.rid = t2.rowid
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "table1"} in results
    assert {"column": "b", "table": "table2"} in results
    assert {"column": "rid", "table": "table1"} in results
    assert {"column": "rowid", "table": "table2"} in results
    assert len(results) == 4

def test_cross_join():
    sql = """
    SELECT *
    FROM table1
    CROSS JOIN table2
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "*", "table": "table1"} in results
    assert {"column": "*", "table": "table2"} in results
    assert len(results) == 2

def test_schema_qualified_table():
    sql = """
    SELECT a
    FROM schema1.table1
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "schema1.table1"} in results
    assert len(results) == 1

def test_schema_with_alias():
    sql = """
    SELECT t.a
    FROM schema1.table1 t
    """

    results = extract_columns_with_tables(sql)
    results = simplify_output(results)

    assert {"column": "a", "table": "schema1.table1"} in results
    assert {"column": "a", "table": "schema1.t"} not in results
    assert len(results) == 1