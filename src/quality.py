"""Módulo quality.py - Funciones de validación y profiling."""

import duckdb


def validate_range(
    conn: duckdb.DuckDBPyConnection,
    table: str,
    column: str,
    min_val: float,
    max_val: float
) -> dict:
    """
    Valida que valores estén en rango.
    
    Args:
        conn: Conexión a DuckDB.
        table: Nombre de la tabla.
        column: Nombre de la columna.
        min_val: Valor mínimo permitido.
        max_val: Valor máximo permitido.
    
    Returns:
        Dict con resultado de validación.
    """
    failed = conn.execute(f"""
        SELECT COUNT(*) FROM {table}
        WHERE {column} NOT BETWEEN {min_val} AND {max_val}
    """).fetchone()[0]
    
    return {
        "rule": f"range_{column}",
        "passed": failed == 0,
        "failed_count": failed,
        "message": f"{column} debe estar entre {min_val} y {max_val}"
    }


def validate_not_null(
    conn: duckdb.DuckDBPyConnection,
    table: str,
    column: str
) -> dict:
    """
    Valida que no haya nulos.
    
    Args:
        conn: Conexión a DuckDB.
        table: Nombre de la tabla.
        column: Nombre de la columna.
    
    Returns:
        Dict con resultado de validación.
    """
    nulls = conn.execute(f"""
        SELECT COUNT(*) FROM {table} WHERE {column} IS NULL
    """).fetchone()[0]
    
    return {
        "rule": f"not_null_{column}",
        "passed": nulls == 0,
        "failed_count": nulls,
        "message": f"{column} no debe tener nulos"
    }


def validate_unique(
    conn: duckdb.DuckDBPyConnection,
    table: str,
    columns: list[str]
) -> dict:
    """
    Valida unicidad de combinación de columnas.
    
    Args:
        conn: Conexión a DuckDB.
        table: Nombre de la tabla.
        columns: Lista de columnas que deben ser únicas juntas.
    
    Returns:
        Dict con resultado de validación.
    """
    cols = ", ".join(columns)
    duplicates = conn.execute(f"""
        SELECT COUNT(*) FROM (
            SELECT {cols}, COUNT(*) as cnt
            FROM {table}
            GROUP BY {cols}
            HAVING COUNT(*) > 1
        )
    """).fetchone()[0]
    
    return {
        "rule": f"unique_{cols.replace(', ', '_')}",
        "passed": duplicates == 0,
        "failed_count": duplicates,
        "message": f"Combinación ({cols}) debe ser única"
    }


def profile_column(
    conn: duckdb.DuckDBPyConnection,
    table: str,
    column: str
) -> dict:
    """
    Genera estadísticas de una columna.
    
    Args:
        conn: Conexión a DuckDB.
        table: Nombre de la tabla.
        column: Nombre de la columna.
    
    Returns:
        Dict con estadísticas de la columna.
    """
    result = conn.execute(f"""
        SELECT
            COUNT(*) AS total,
            COUNT({column}) AS non_null,
            COUNT(*) - COUNT({column}) AS nulls,
            COUNT(DISTINCT {column}) AS distinct_count
        FROM {table}
    """).fetchone()
    
    return {
        "column": column,
        "total_rows": result[0],
        "non_null": result[1],
        "null_count": result[2],
        "distinct_count": result[3],
        "null_pct": round(result[2] / result[0] * 100, 2) if result[0] > 0 else 0
    }


def run_validations(conn: duckdb.DuckDBPyConnection, table: str) -> list[dict]:
    """
    Ejecuta suite de validaciones estándar para datos meteorológicos.
    
    Args:
        conn: Conexión a DuckDB.
        table: Tabla a validar.
    
    Returns:
        Lista de resultados de validación.
    """
    return [
        validate_range(conn, table, "temperature_celsius", -50, 60),
        validate_range(conn, table, "humidity", 0, 100),
        validate_not_null(conn, table, "location_name"),
        validate_not_null(conn, table, "last_updated"),
        validate_unique(conn, table, ["location_name", "last_updated"]),
    ]
