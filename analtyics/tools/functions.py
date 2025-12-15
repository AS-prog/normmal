from typing import Any, Dict, Optional
from pathlib import Path
import duckdb
import pandas as pd


def get_connection(db_path: str = "data/weather.duckdb") -> duckdb.DuckDBPyConnection:
    """
    Abrir y devolver una conexión a DuckDB apuntando al archivo indicado.
    El llamador es responsable de cerrar la conexión con conn.close().
    """
    return duckdb.connect(database=db_path)


def load_sql_file(sql_file_path: str, params: Optional[Dict[str, Any]] = None) -> str:
    """
    Lee un archivo SQL y retorna su contenido como string.
    Soporta parametrización usando formato {param}.
    
    Args:
        sql_file_path: Ruta al archivo SQL (relativa al directorio de trabajo actual)
        params: Parámetros opcionales para sustituir en el SQL usando formato {param}
    
    Returns:
        String con el contenido SQL (parametrizado si se pasan params)
    """
    path = Path(sql_file_path)
    
    if not path.exists():
        raise FileNotFoundError(f"❌ Archivo SQL no encontrado: {path.absolute()}")
    
    sql_content = path.read_text(encoding="utf-8")
    
    # Si hay parámetros, aplicar formato
    if params:
        sql_content = sql_content.format(**params)
    
    return sql_content


def run_query(
    conn: duckdb.DuckDBPyConnection,
    sql_string: str
) -> pd.DataFrame:
    """
    Ejecuta una consulta SQL (como string) y devuelve un DataFrame.

    Args:
        conn: Conexión DuckDB (pasada explícitamente).
        sql_string: String con la consulta SQL a ejecutar.

    Returns:
        pd.DataFrame con los resultados de la consulta.
    """
    return conn.execute(sql_string).fetchdf()
