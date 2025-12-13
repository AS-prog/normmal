"""Módulo dimensional.py - Modelo dimensional (capa curated)."""

import duckdb

from src.utils.sql_loader import load_sql_with_params, get_sql_dir


SQL_DIR = get_sql_dir(__file__)


def create_dim_location(
    conn: duckdb.DuckDBPyConnection,
    source: str = "staging.weather_cleaned"
) -> int:
    """
    Crea dimensión de ubicaciones.
    
    Args:
        conn: Conexión a DuckDB.
        source: Tabla origen en staging.
    
    Returns:
        Filas en la dimensión.
    """
    sql = load_sql_with_params(SQL_DIR / "dim_location.sql", source=source)
    conn.execute(sql)
    return conn.execute("SELECT COUNT(*) FROM curated.dim_location").fetchone()[0]


def create_dim_date(
    conn: duckdb.DuckDBPyConnection,
    source: str = "staging.weather_cleaned"
) -> int:
    """
    Crea dimensión de fechas.
    
    Args:
        conn: Conexión a DuckDB.
        source: Tabla origen en staging.
    
    Returns:
        Filas en la dimensión.
    """
    sql = load_sql_with_params(SQL_DIR / "dim_date.sql", source=source)
    conn.execute(sql)
    return conn.execute("SELECT COUNT(*) FROM curated.dim_date").fetchone()[0]


def create_weather_fact(
    conn: duckdb.DuckDBPyConnection,
    source: str = "staging.weather_cleaned"
) -> int:
    """
    Crea tabla de hechos meteorológicos.
    
    Args:
        conn: Conexión a DuckDB.
        source: Tabla origen en staging.
    
    Returns:
        Filas en la fact table.
    """
    sql = load_sql_with_params(SQL_DIR / "weather_fact.sql", source=source)
    conn.execute(sql)
    return conn.execute("SELECT COUNT(*) FROM curated.weather_fact").fetchone()[0]


def run_curated(conn: duckdb.DuckDBPyConnection) -> dict[str, int]:
    """
    Ejecuta todas las transformaciones de curated.
    
    El orden es importante: primero dimensiones, luego facts.
    
    Args:
        conn: Conexión a DuckDB.
    
    Returns:
        Dict con tabla y cantidad de filas.
    """
    return {
        "curated.dim_location": create_dim_location(conn),
        "curated.dim_date": create_dim_date(conn),
        "curated.weather_fact": create_weather_fact(conn),
    }
