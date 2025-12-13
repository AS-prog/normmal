# Weather Data Pipeline

Pipeline de ingeniería de datos para procesar datos meteorológicos usando Python + DuckDB.

## Stack

- **UV** - Gestor de paquetes
- **DuckDB** - Base de datos analítica
- **Pandas** - Manipulación de datos

## Arquitectura

El pipeline transforma datos crudos en un modelo dimensional con 3 capas:

```
CSV crudo → raw → staging → curated
```

| Capa | Propósito |
|------|-----------|
| `raw` | Datos sin transformar |
| `staging` | Datos limpios y normalizados |
| `curated` | Modelo dimensional (dims + facts) |

## Instalación

```bash
# Instalar uv (si no lo tienes)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Instalar dependencias
uv sync
```

## Uso

1. Coloca `GlobalWeatherRepository.csv` en `data/raw/`

2. Ejecuta el pipeline:

```bash
uv run python scripts/run_pipeline.py
```

3. Verifica los resultados:

```bash
uv run python -c "
import duckdb
conn = duckdb.connect('data/weather.duckdb', read_only=True)
for t in ['raw.weather_readings', 'staging.weather_cleaned', 'curated.dim_location', 'curated.dim_date', 'curated.weather_fact']:
    print(f'{t}: {conn.execute(f\"SELECT COUNT(*) FROM {t}\").fetchone()[0]} filas')
"
```

## Estructura del proyecto

```text
├── pyproject.toml
├── data/
│   ├── raw/
│   │   └── GlobalWeatherRepository.csv
│   └── weather.duckdb              # Generado por pipeline
├── src/
│   ├── __init__.py
│   ├── db/
│   │   └── connection.py           # Singleton conexión DuckDB
│   ├── ingestion/
│   │   └── loader.py               # CSV → raw layer
│   ├── quality/
│   │   └── __init__.py             # Placeholder
│   └── transformations/
│       └── weather.py              # raw → staging → curated
├── scripts/
│   └── run_pipeline.py             # Orquestador
└── tests/
    └── __init__.py
```

## Modelo Dimensional

### curated.dim_location
Dimensión de ubicaciones geográficas.

### curated.dim_date
Dimensión de fechas con atributos derivados (season, is_weekend).

### curated.weather_fact
Tabla de hechos con métricas meteorológicas y calidad del aire.

## Tests

```bash
uv run pytest
```
