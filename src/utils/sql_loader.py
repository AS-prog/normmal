"""Módulo sql_loader.py - Utilidades para cargar SQL desde archivos."""

from pathlib import Path
from typing import Any


def load_sql(sql_path: str | Path) -> str:
    """
    Carga contenido SQL desde un archivo.
    
    Args:
        sql_path: Ruta al archivo .sql
    
    Returns:
        Contenido SQL como string.
    
    Raises:
        FileNotFoundError: Si el archivo no existe.
    """
    path = Path(sql_path)
    if not path.exists():
        raise FileNotFoundError(f"SQL file not found: {path}")
    
    return path.read_text(encoding="utf-8")


def load_sql_with_params(sql_path: str | Path, **params: Any) -> str:
    """
    Carga SQL desde archivo y reemplaza parámetros.
    
    Los parámetros en el SQL deben estar en formato {param_name}.
    
    Args:
        sql_path: Ruta al archivo .sql
        **params: Parámetros a reemplazar en el SQL.
    
    Returns:
        SQL con parámetros sustituidos.
    
    Example:
        >>> load_sql_with_params("query.sql", source="raw.data", target="staging.clean")
        # Si query.sql contiene: CREATE TABLE {target} AS SELECT * FROM {source}
        # Retorna: CREATE TABLE staging.clean AS SELECT * FROM raw.data
    """
    sql = load_sql(sql_path)
    return sql.format(**params)


def get_sql_dir(module_path: str | Path) -> Path:
    """
    Obtiene el directorio sql/ relativo a un módulo.
    
    Args:
        module_path: __file__ del módulo que llama.
    
    Returns:
        Path al directorio sql/ junto al módulo.
    """
    return Path(module_path).parent / "sql"
