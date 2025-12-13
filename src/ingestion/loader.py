"""Módulo loader.py - Funciones de ingesta (capa raw)."""

import duckdb
from pathlib import Path

from src.utils.sql_loader import load_sql_with_params, get_sql_dir


SQL_DIR = get_sql_dir(__file__)


def ingest_csv(
    conn: duckdb.DuckDBPyConnection,
    csv_path: str | Path,
    table_name: str,
    schema: str = "raw"
) -> int:
    """
    Carga un CSV a DuckDB usando SQL externo.
    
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
        raise FileNotFoundError(f"CSV no existe: {csv_path}")
    
    target = f"{schema}.{table_name}"
    
    sql = load_sql_with_params(
        SQL_DIR / "ingest_csv.sql",
        target=target,
        csv_path=str(csv_path)
    )
    
    conn.execute(sql)
    return get_row_count(conn, target)


def get_row_count(conn: duckdb.DuckDBPyConnection, table: str) -> int:
    """Retorna el número de filas de una tabla."""
    return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def list_tables(conn: duckdb.DuckDBPyConnection, schema: str | None = None) -> list[str]:
    """Lista tablas disponibles en el warehouse."""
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
