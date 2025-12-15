"""
Herramientas de análisis para notebooks.
Contiene funciones para conectar a DuckDB, cargar SQL y ejecutar queries.
"""

from .functions import get_connection, load_sql_file, run_query

__all__ = ["get_connection", "load_sql_file", "run_query"]
