"""Módulo cleaner.py - Funciones de limpieza (capa staging)."""

import duckdb

from src.utils.sql_loader import load_sql_with_params, get_sql_dir


SQL_DIR = get_sql_dir(__file__)


def clean_weather_data(
    conn: duckdb.DuckDBPyConnection,
    source: str = "raw.weather_readings",
    target: str = "staging.weather_cleaned"
) -> int:
    """
    Limpia datos meteorológicos: raw → staging.
    
    Transformaciones (definidas en sql/clean_weather_data.sql):
    - Parseo de last_updated a TIMESTAMP
    - Normalización de condition_text
    - Renombrado de columnas especiales
    - Deduplicación por location_name + last_updated
    
    Args:
        conn: Conexión a DuckDB.
        source: Tabla origen.
        target: Tabla destino.
    
    Returns:
        Filas procesadas.
    """
    sql = load_sql_with_params(
        SQL_DIR / "clean_weather_data.sql",
        source=source,
        target=target
    )
    
    conn.execute(sql)
    return conn.execute(f"SELECT COUNT(*) FROM {target}").fetchone()[0]


def run_staging(conn: duckdb.DuckDBPyConnection) -> dict[str, int]:
    """
    Ejecuta todas las transformaciones de staging.
    
    Args:
        conn: Conexión a DuckDB.
    
    Returns:
        Dict con tabla y cantidad de filas.
    """
    return {
        "staging.weather_cleaned": clean_weather_data(conn),
    }
