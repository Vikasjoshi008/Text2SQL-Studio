import sqlite3
import re


def parse_schema_to_ddl(database_context: str) -> str:
    """
    Converts schema text like:
      Table users(id, name, age, city)
    into SQLite CREATE TABLE statements.
    """
    ddl_parts = []
    pattern = r"Table\s+(\w+)\s*\(([^)]+)\)"
    matches = re.findall(pattern, database_context, re.IGNORECASE)

    for table_name, columns_str in matches:
        columns = [c.strip() for c in columns_str.split(",") if c.strip()]
        col_defs = ", ".join(f'"{c}"' for c in columns)
        ddl_parts.append(f'CREATE TABLE "{table_name}" ({col_defs});')

    return "\n".join(ddl_parts)


def _seed_sample_data(conn: sqlite3.Connection, database_context: str):
    """
    Inserts realistic sample rows into each parsed table so the preview
    isn't empty. Uses column-name heuristics.
    """
    pattern = r"Table\s+(\w+)\s*\(([^)]+)\)"
    matches = re.findall(pattern, database_context, re.IGNORECASE)

    for table_name, columns_str in matches:
        cols = [c.strip() for c in columns_str.split(",") if c.strip()]
        if not cols:
            continue

        # Generate 3 sample rows per table
        for row_idx in range(1, 4):
            placeholders = ", ".join(["?"] * len(cols))
            values = []
            for c in cols:
                cl = c.lower()
                if cl == "id" or cl.endswith("_id"):
                    values.append(row_idx)
                elif "age" in cl:
                    values.append(20 + row_idx * 10)  # 30, 40, 50
                elif "name" in cl or "city" in cl or "title" in cl:
                    values.append(f"{c}_{row_idx}")
                elif "price" in cl or "amount" in cl or "salary" in cl:
                    values.append(row_idx * 100)
                elif "date" in cl or "created" in cl:
                    values.append(f"2026-01-0{row_idx}")
                else:
                    values.append(f"val_{row_idx}")

            try:
                conn.execute(
                    f'INSERT INTO "{table_name}" VALUES ({placeholders})',
                    values,
                )
            except sqlite3.Error:
                pass


def execute_sql_sandbox(database_context: str, sql_query: str) -> dict:
    """
    Executes the generated SQL in an in-memory SQLite database.
    Returns: { success, rows, columns, error }
    """
    ddl = parse_schema_to_ddl(database_context)
    if not ddl:
        return {
            "success": False,
            "rows": [],
            "columns": [],
            "error": "Could not parse schema. Expected format: Table users(id, name, age, city)",
        }

    # Safety: only allow SELECT in the sandbox
    normalized = sql_query.strip().lstrip("(").lower()
    if not normalized.startswith("select"):
        return {
            "success": False,
            "rows": [],
            "columns": [],
            "error": "Only SELECT queries are allowed in the sandbox preview.",
        }

    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row

    try:
        conn.executescript(ddl)
        _seed_sample_data(conn, database_context)

        cursor = conn.cursor()
        cursor.execute(sql_query)
        rows = [dict(r) for r in cursor.fetchall()]
        columns = [desc[0] for desc in cursor.description] if cursor.description else []

        return {
            "success": True,
            "rows": rows[:100],
            "columns": columns,
            "error": None,
        }
    except sqlite3.Error as e:
        return {
            "success": False,
            "rows": [],
            "columns": [],
            "error": str(e),
        }
    finally:
        conn.close()