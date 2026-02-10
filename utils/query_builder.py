from typing import Dict, List, Tuple, Any


def query_builder(filters: Dict[str, Any], table_name: str) -> Tuple[str, List[Any]]:
    clauses: List[str] = []
    params: List[Any] = []

    for column, value in filters.items():
        if column is None or value is None or column == "" or value == "":
            continue

        clauses.append(f"{column} = ?")
        params.append(value)

    where: str = " AND ".join(clauses)
    sql: str = f"SELECT * FROM {table_name}"

    if where:
        sql += " WHERE " + where

    return sql, params


def query_editor(
    filters: Dict[str, Any], updates: Dict[str, Any], table_name: str
) -> Tuple[str, List[Any]]:
    set_clauses: List[str] = []
    where_clauses: List[str] = []
    params: List[Any] = []

    for column, value in updates.items():
        if column is None or value is None or column == "" or value == "":
            continue
        set_clauses.append(f"{column} = ?")
        params.append(value)

    for column, value in filters.items():
        if column is None or value is None or column == "" or value == "":
            continue
        where_clauses.append(f"{column} = ?")
        params.append(value)

    if not set_clauses:
        raise Exception("No fields to update")

    set_sql: str = ", ".join(set_clauses)
    where_sql: str = " AND ".join(where_clauses)

    sql: str = f"UPDATE {table_name} SET {set_sql}"

    if where_sql:
        sql += " WHERE " + where_sql

    return sql, params
