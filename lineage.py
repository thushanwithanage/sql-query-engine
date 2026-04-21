from typing import Union
import sqlglot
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
            alias_map = {}
            is_table = {}

            for name, source in scope.sources.items():
                if isinstance(source, sqlglot.exp.Table):
                    alias_map[name] = source.name
                    is_table[source.name] = True
                elif isinstance(source, Scope):
                    alias_map[name] = f"{name}"
                    is_table[name] = False
                    sub_scopes[name] = source

            default_table = list(alias_map.values())[0] if len(alias_map) == 1 else "unknown"
            
            for col in scope.columns:
                col_name = getattr(col, "name", None)
                table_alias = getattr(col, "table", None)

                if not col_name:
                    continue

                table_name = alias_map.get(table_alias, table_alias or default_table)
                table_status = is_table.get(table_name, False)

                key = (col_name, table_name, table_status)
                if key not in columns_set:
                    columns_set.add(key)
                    results.append({
                        "column": col_name,
                        "table": table_name,
                        "is_table": table_status
                    })

    except Exception:
        return results
    
    #print("All results:", results)

    non_tables = set()
    for col in results:
        if col["is_table"] == False:
            non_tables.add(col["table"])
    
    #print("Non-tables:", non_tables)

    table_results = [col for col in results if col["is_table"] == True]
    non_table_results = [col for col in results if col["is_table"] == False]

    #print("Table results:", table_results)
    #print("Non-table results:", non_table_results)

    non_table_values = []
    if len(non_tables) > 0:
        for value in non_tables:
            #print(value)

            if value not in sub_scopes:
                continue

            sql = sub_scopes[value].expression.sql()
            #print(sql)

            non_table_values = extract_columns_with_tables(sql)
            #print(f"{value} Non table values:", non_table_values)

            for item in non_table_values:
                item["non_table"] = value

            # Step 1: create lookup
            lookup = {
                (item["non_table"], item["column"]): item["table"]
                for item in non_table_values
            }

            # Step 2: update
            for item in non_table_results:
                key = (item["table"], item["column"])
                if key in lookup:
                    item["table"] = lookup[key]
                    item["is_table"] = True

    #print("Table results:", table_results)
    #print("Non-table results:", non_table_results)

    return table_results + non_table_results