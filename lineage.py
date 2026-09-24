from typing import Union
import sqlglot
from sqlglot import exp
from sqlglot.expressions import Table
from sqlglot.optimizer.scope import build_scope, Scope

def extract_columns_with_tables(sql: Union[str, sqlglot.exp.Expression]):    
    results = []
    columns_set = set()

    try:
        statement = sqlglot.parse_one(sql) if isinstance(sql, str) else sql
    except Exception:
        return results

    try:
        root = build_scope(statement)
        if not root:
            return results
    except Exception:
        return results

    try:
        sub_scopes = {}

        for scope in root.traverse():
            #print("Scope", scope)
            alias_map = {}
            is_table = {}
            
            for name, source in scope.sources.items():
                #print(f"Processing source: {name} with source expression: {source} in scope {scope}")
                if isinstance(source, sqlglot.exp.Table):
                    #print(f"Table name is , {source.db}")
                    #alias_map[name] = source.name
                    #is_table[source.name] = True
                    #print(f"Identified table: {source.name} with alias: {name} in scope {scope}")
                    table_name = source.name if source.name else None
                    schema_name = source.db if source.db else None

                    #print("Processing table source:", source, "Table name:", table_name, "Schema name:", schema_name)

                    # Merge into full name
                    full_name = ".".join(
                        part for part in [schema_name, table_name] if part
                    )

                    alias_map[name] = full_name
                    is_table[full_name] = True
                elif isinstance(source, Scope):
                    alias_map[name] = f"{name}"
                    is_table[name] = False
                    sub_scopes[name] = source
                    #print(f"Identified sub-scope: {name} in scope {scope}")
                        
            from_source = None
            
            # Retrieve the FROM source in the scope
            if isinstance(scope.expression, sqlglot.exp.Select) and len(scope.tables) == 1:
                from_clause = scope.expression.args.get("from_")
                if from_clause:
                    from_expr = from_clause.this if hasattr(from_clause, 'this') else from_clause
                    #print(f"FROM expression for scope {scope}: {from_expr}")
                    if isinstance(from_expr, sqlglot.exp.Table):
                        from_source = from_expr.name
                    elif isinstance(from_expr, sqlglot.exp.Identifier):
                        from_source = from_expr.this
                    elif hasattr(from_expr, 'name'):
                        from_source = from_expr.name
            
            #print("From source for scope", scope, "is", from_source)
            
            #default_table = from_source or (list(alias_map.values())[0] if len(alias_map) == 1 else "unknown")

            default_table = list(alias_map.values())[0] if len(alias_map) == 1 else "unknown"
            
            #print(f"Default table for scope {scope}: {default_table}")

            # Retrieve the SELECT * expressions
            select_exprs = scope.expression.expressions if hasattr(scope.expression, "expressions") else []

            #print("Select expressions:", select_exprs)

            for expr in select_exprs:
                # Select * case
                if isinstance(expr, sqlglot.exp.Star):
                    #print("Processing SELECT * (no alias)")
                    #print("Alias map for SELECT *:", alias_map)

                    for table_name in alias_map.values():
                        is_tbl = is_table.get(table_name, False)

                        if is_tbl:
                            key = ("*", table_name, is_tbl)
                            if key not in columns_set:
                                columns_set.add(key)
                                results.append({
                                    "column": "*",
                                    "table": table_name,
                                    "is_table": is_tbl
                                })
                                #print(results)
                        else:
                            print("Not a table:", table_name)
                            expr = sub_scopes[table_name].expression
                            tables = [t.name for t in expr.find_all(sqlglot.exp.Table)]
                            #print(f"Tables found in sub-scope '{table_name}': {tables}")
                            for table in tables:
                                key = ("*", table, True)
                                #if key not in columns_set:
                                    #columns_set.add(key)
                                    #results.append({
                                    #    "column": "*",
                                    #    "table": table,
                                    #    "is_table": True
                                    #})

                # Column wrapping case
                elif isinstance(expr, sqlglot.exp.Column) and isinstance(expr.this, sqlglot.exp.Star):
                    #print("Processing SELECT alias.*")

                    table_alias = expr.table
                    #print("Table alias", table_alias, "Alias map", alias_map)
                    #print("Subscopes", sub_scopes)
                    #print("Is table map", is_table)

                    if table_alias and table_alias in alias_map:
                        #print("Table alias found")
                        table_name = alias_map[table_alias]
                        #if isinstance(table_name, sqlglot.exp.Table):
                        if is_table.get(table_name, False):
                            #print("Table name is a Table expression:", table_name)
                            is_tbl = True
                            #print("Identified table:", table_name, "for alias:", table_alias)
                            key = ("*", table_name, is_tbl)
                            if key not in columns_set:
                                columns_set.add(key)
                                results.append({
                                    "column": "*",
                                    "table": table_name,
                                    "is_table": is_tbl
                                })
                                #print(results)
                        else:
                            #print("Alias does not correspond to a table:", table_alias)
                            #print("Scope", scope.derived_tables[0].this.from_.this.this.this)
                            derived_query = scope.derived_tables[0].this
                            #print("Derived query : ", derived_query)
                            #for table in derived_query.find_all(Table):
                                #table_name = table.name # Only considered the first table for testing purposes
                                #print("Table found in derived query:", table_name)
                                #is_tbl = True



                        #print("Table alias", table_alias, "Table name", table_name, "Is table", is_tbl)
                    elif table_alias:
                        #print("Table alias not found")
                        parent = scope.parent
                        found = False

                        while parent:
                            if table_alias in parent.sources:
                                source = parent.sources[table_alias]
                                if isinstance(source, sqlglot.exp.Table):
                                    table_name = source.name
                                    is_tbl = True
                                    found = True
                                    break
                            parent = parent.parent

                        if not found:
                            table_name = table_alias
                            is_tbl = False
                        else:
                            table_name = default_table
                            is_tbl = is_table.get(table_name, False)
                    
                    #print("Table alias", table_alias, "Table name", table_name, "Is table", is_tbl)


                        key = ("*", table_name, is_tbl)
                        if key not in columns_set:
                            columns_set.add(key)
                            results.append({
                                "column": "*",
                                "table": table_name,
                                "is_table": is_tbl
                            })
                            #print(results)
            
            # for col in scope.expression.find_all(exp.Column):
            for col in scope.columns: 
                #print(f"Processing column: {col} in scope {scope}")

                if col.find_ancestor(type(scope.expression)) != scope.expression:
                    continue

                col_name = getattr(col, "name", None)
                table_alias = getattr(col, "table", None)  

                #print(f"Processing column: {col} with table alias: {table_alias} with alias map {alias_map} (Total tables {len(scope.tables)})")

                if not col_name:
                    continue

                # Retrieve the table of the column
                if table_alias and table_alias in alias_map:
                    table_name = alias_map[table_alias]
                    #print("Table alias found in alias map:", table_alias, "Table name:", table_name)
                elif table_alias:
                    #print("Table alias not found in alias map")
                    parent = scope.parent
                    found = False
                    
                    while parent:
                        if table_alias in parent.sources:
                            source = parent.sources[table_alias]
                            if isinstance(source, sqlglot.exp.Table):
                                table_name = source.name
                                found = True
                                #print("Found table alias in parent scope:", table_alias, "Table name:", table_name)
                                break
                        parent = parent.parent
                    #print("Parent table_name", table_name)

                    if not found:
                        table_name = table_alias
                elif len(alias_map) == 1:
                    #print("Setting default table for column without alias")
                    table_name = default_table
                elif len(alias_map) > 1:
                    #print("Setting table name for sql with multiple sources and no alias")
                    table_name = from_source or "unknown"
                else:
                    continue

                table_status = is_table.get(table_name, False)

                #print(f"Processing column: {col} with table {table_name} in scope {scope} with table status {table_status}")

                key = (col_name, table_name, table_status)
                if key not in columns_set:
                    columns_set.add(key)
                    results.append({
                        "column": col_name,
                        "table": table_name,
                        "is_table": table_status
                    })
                    #print(results)
            
            for col in scope.expression.find_all(exp.Column): 
                #print(f"Processing column: {col} in scope {scope}")

                if col.find_ancestor(type(scope.expression)) != scope.expression:
                    continue

                select_exprs = scope.expression.expressions if hasattr(scope.expression, "expressions") else []

                select_aliases = {
                    expr.alias
                    for expr in select_exprs
                    if hasattr(expr, "alias") and expr.alias
                }

                if any(col in expr.find_all(exp.Column) for expr in select_exprs):
                    continue

                if col.name in select_aliases:
                    continue

                col_name = getattr(col, "name", None)
                table_alias = getattr(col, "table", None)  

                #print(f"Processing expression column: {col}")

                #print("Select expressions in expression columns:", select_exprs)

                if not col_name:
                    continue

                # Retrieve the table of the column
                if table_alias and table_alias in alias_map:
                    table_name = alias_map[table_alias]
                    #print("Table alias found in alias map:", table_alias, "Table name:", table_name)
                elif table_alias:
                    #print("Table alias not found in alias map")
                    parent = scope.parent
                    found = False
                    
                    while parent:
                        if table_alias in parent.sources:
                            source = parent.sources[table_alias]
                            if isinstance(source, sqlglot.exp.Table):
                                table_name = source.name
                                found = True
                                #print("Found table alias in parent scope:", table_alias, "Table name:", table_name)
                                break
                        parent = parent.parent
                    #print("Parent table_name", table_name)

                    if not found:
                        table_name = table_alias
                elif len(alias_map) == 1:
                    #print("Setting default table for column without alias")
                    table_name = default_table
                elif len(alias_map) > 1:
                    #print("Setting table name for sql with multiple sources and no alias")
                    table_name = from_source or "unknown"
                else:
                    continue

                table_status = is_table.get(table_name, False)

                #print(f"Processing column: {col} with table {table_name} in scope {scope} with table status {table_status}")

                key = (col_name, table_name, table_status)
                if key not in columns_set:
                    columns_set.add(key)
                    results.append({
                        "column": col_name,
                        "table": table_name,
                        "is_table": table_status
                    })
                    print(results)



    except Exception as e:
        #print(f"Exception: {e}")
        return results
    
    non_tables = set()
    for col in results:
        if col["is_table"] == False:
            non_tables.add(col["table"])

    table_results = [col for col in results if col["is_table"] == True]
    non_table_results = [col for col in results if col["is_table"] == False]

    #print(f"Table results: {table_results}")
    #print(f"Non-table results: {non_table_results}")

    non_table_values = []
    if len(non_tables) > 0:
        for value in non_tables:
            #print(f"Processing non-table value: {value}")
            if value not in sub_scopes:
                #print("Value not found in sub scopes:", value)
                continue

            # Retrieve the SQL
            sql = sub_scopes[value].expression.sql()
            #print(f"Original SQL for non-table value '{value}':{sql}")
            
            # Replace CTE regferences with respective subqueries
            while any(table_name in sub_scopes for table in sqlglot.parse_one(sql).find_all(sqlglot.exp.Table) for table_name in [table.name]):
                sql = replace_cte_with_subquery(sql, sub_scopes)
                #print("Updated SQL after replacing:", sql)
            
            non_table_values = extract_columns_with_tables(sql)
            #print(f"Extracted columns for non-table value '{value}': {non_table_values}")

            for item in non_table_values:
                item["non_table"] = value

            #print("Non-table values:", non_table_values)

            # Create lookup
            lookup = {
                (item["non_table"], item["column"]): item["table"]
                for item in non_table_values
            }

            #print("Lookup for non-table values:", lookup)

            # Update table info
            for item in non_table_results:
                key_exact = (item["table"], item["column"])
                key_wildcard = (item["table"], "*")

                if key_exact in lookup:
                    item["table"] = lookup[key_exact]
                    item["is_table"] = True
                elif key_wildcard in lookup:
                    item["table"] = lookup[key_wildcard]
                    item["is_table"] = True

    return table_results + non_table_results

def replace_cte_with_subquery(sql: str, sub_scopes: dict) -> str:
    try:
        statement = sqlglot.parse_one(sql)
        
        # Retrieve table references in the FROM clause
        for table in statement.find_all(sqlglot.exp.Table):
            table_name = table.name
            
            # Check the table name exists in sub scopes
            if table_name in sub_scopes:
                subquery_expr = sub_scopes[table_name].expression
                
                # Create a subquery with alias
                subquery_with_alias = sqlglot.exp.Subquery(
                    this=subquery_expr,
                    alias=sqlglot.exp.TableAlias(this=sqlglot.exp.Identifier(this=table_name))
                )
                
                # Replace the table with the subquery
                table.replace(subquery_with_alias)
        
        return statement.sql()
    except Exception as e:
        #print(f"Error replacing CTE: {e}")
        return sql