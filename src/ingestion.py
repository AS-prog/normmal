"""Módulo ingestion.py - Funciones de carga de datos."""

import duckdb
from pathlib import Path


def ingest_csv(
    conn: duckdb.DuckDBPyConnection,
    csv_path: str | Path,
    table_name: str,
    schema: str = "raw"
) -> int:
    """
    Carga un CSV a DuckDB.
    
    Args:
        conn: Conexión activa a DuckDB.
        csv_path: Ruta al archivo CSV.
        table_name: Nombre de la tabla destino.
        schema: Schema destino (default: raw).
    
    Returns:
        Número de filas cargadas.
    
    Raises:
        FileNotFoundError: Si el CSV no existe.
    """
    csv_path = Path(csv_path).resolve()
    if not csv_path.exists():
        raise FileNotFoundError(f"No existe: {csv_path}")
    
    full_name = f"{schema}.{table_name}"
    
    conn.execute(f"""
        CREATE OR REPLACE TABLE {full_name} AS
        SELECT * FROM read_csv_auto('{csv_path}', header=true)
    """)
    
    return get_row_count(conn, full_name)


def get_row_count(conn: duckdb.DuckDBPyConnection, table: str) -> int:
    """
    Retorna el número de filas de una tabla.
    
    Args:
        conn: Conexión a DuckDB.
        table: Nombre completo de la tabla (schema.table).
    
    Returns:
        Número de filas.
    """
    return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def list_tables(conn: duckdb.DuckDBPyConnection, schema: str | None = None) -> list[str]:
    """
    Lista tablas disponibles.
    
    Args:
        conn: Conexión a DuckDB.
        schema: Filtrar por schema. None para todos los schemas del warehouse.
    
    Returns:
        Lista de nombres de tablas (schema.table).
    """
    if schema:
        where = f"WHERE table_schema = '{schema}'"
    else:
        where = "WHERE table_schema IN ('raw', 'staging', 'curated', 'quality')"
    
    query = f"""
        SELECT table_schema || '.' || table_name 
        FROM information_schema.tables 
        {where}
        ORDER BY table_schema, table_name
    """
    return [row[0] for row in conn.execute(query).fetchall()]


def get_column_info(conn: duckdb.DuckDBPyConnection, table: str) -> list[dict]:
    """
    Obtiene información de columnas de una tabla.
    
    Args:
        conn: Conexión a DuckDB.
        table: Nombre de la tabla (schema.table).
    
    Returns:
        Lista de dicts con info de cada columna.
    """
    parts = table.split(".")
    schema = parts[0] if len(parts) > 1 else "main"
    table_name = parts[-1]
    
    query = f"""
        SELECT column_name, data_type, is_nullable
        FROM information_schema.columns
        WHERE table_schema = '{schema}' AND table_name = '{table_name}'
        ORDER BY ordinal_position
    """
    
    return [
        {"name": row[0], "type": row[1], "nullable": row[2]}
        for row in conn.execute(query).fetchall()
    ]
