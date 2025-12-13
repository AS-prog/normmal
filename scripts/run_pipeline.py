#!/usr/bin/env python3
"""Script run_pipeline.py - Orquestador del pipeline."""

import logging
import sys
from pathlib import Path

# Agregar directorio raíz al path para imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.db import get_ready_connection
from src.ingestion.loader import ingest_csv, list_tables, get_row_count
from src.staging.cleaner import run_staging
from src.curated.dimensional import run_curated
from src.quality import run_validations

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%H:%M:%S"
)
log = logging.getLogger(__name__)


def main():
    """Ejecuta el pipeline completo."""
    # Rutas
    project_root = Path(__file__).parent.parent
    csv_path = project_root / "data" / "raw" / "GlobalWeatherRepository.csv"
    db_path = project_root / "data" / "weather.duckdb"
    
    log.info("=" * 60)
    log.info("Weather Data Pipeline - Iniciando")
    log.info("=" * 60)
    
    # Verificar CSV
    if not csv_path.exists():
        log.error(f"CSV no encontrado: {csv_path}")
        log.info("Coloca GlobalWeatherRepository.csv en data/raw/")
        return
    
    # Conexión
    log.info(f"Conectando a DuckDB: {db_path}")
    conn = get_ready_connection(db_path)
    
    # Ingesta
    log.info(f"Ingestando: {csv_path.name} → raw.weather_readings")
    rows = ingest_csv(conn, csv_path, "weather_readings")
    log.info(f"  → {rows:,} filas cargadas")
    
    # Staging: raw → staging
    log.info("Ejecutando staging (limpieza)...")
    staging_stats = run_staging(conn)
    for table, count in staging_stats.items():
        log.info(f"  → {table}: {count:,} filas")
    
    # Curated: staging → modelo dimensional
    log.info("Ejecutando curated (modelo dimensional)...")
    curated_stats = run_curated(conn)
    for table, count in curated_stats.items():
        log.info(f"  → {table}: {count:,} filas")
    
    # Validaciones
    log.info("Validando datos...")
    results = run_validations(conn, "staging.weather_cleaned")
    for r in results:
        status = "✓" if r["passed"] else "✗"
        log.info(f"  {status} {r['rule']}: {r['message']}")
    
    # Resumen
    log.info("=" * 60)
    log.info("Resumen de tablas")
    log.info("=" * 60)
    for table in list_tables(conn):
        count = get_row_count(conn, table)
        log.info(f"  {table}: {count:,} filas")
    
    conn.close()
    log.info("=" * 60)
    log.info("Pipeline completado exitosamente")
    log.info("=" * 60)


if __name__ == "__main__":
    main()
