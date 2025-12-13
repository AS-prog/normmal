"""Módulo db.py - Funciones de conexión a DuckDB."""

import duckdb
from pathlib import Path


def create_connection(db_path: str | Path | None = None) -> duckdb.DuckDBPyConnection:
    """
    Crea una nueva conexión a DuckDB.
    
    Args:
        db_path: Ruta al archivo .duckdb. None para memoria.
    
    Returns:
        Conexión a DuckDB.
    """
    path = str(db_path) if db_path else ":memory:"
    return duckdb.connect(path)


def init_schemas(conn: duckdb.DuckDBPyConnection) -> None:
    """Inicializa los schemas del data warehouse."""
    schemas = ["raw", "staging", "curated", "quality"]
    for schema in schemas:
        conn.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")


def get_ready_connection(db_path: str | Path | None = None) -> duckdb.DuckDBPyConnection:
    """
    Crea conexión e inicializa schemas en un solo paso.
    
    Args:
        db_path: Ruta al archivo .duckdb. None para memoria.
    
    Returns:
        Conexión lista con schemas inicializados.
    """
    conn = create_connection(db_path)
    init_schemas(conn)
    return conn
