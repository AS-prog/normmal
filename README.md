# Weather Data Pipeline

Pipeline de ingeniería de datos para procesar datos meteorológicos usando Python + DuckDB.

## Stack

- **UV** - Gestor de paquetes moderno y rápido
- **DuckDB** - Base de datos analítica columnar embebida
- **Python 3.10+** - Paradigma funcional (sin clases)

## Arquitectura

El pipeline transforma datos crudos en un modelo dimensional con 3 capas:

```
CSV crudo → raw → staging → curated
```

| Capa | Propósito | Transformaciones |
|------|-----------|------------------|
| `raw` | Datos sin transformar | Carga directa del CSV |
| `staging` | Datos limpios | Parsing, deduplicación, normalización |
| `curated` | Modelo dimensional | Facts + Dimensions |

## Instalación

```bash
# Instalar uv (si no lo tienes)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clonar e instalar dependencias
git clone <repo>
cd normmal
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

## Estructura del Proyecto

```
├── pyproject.toml              # Configuración UV y dependencias
├── uv.lock                     # Lockfile de dependencias
├── data/
│   ├── raw/
│   │   └── GlobalWeatherRepository.csv
│   └── weather.duckdb          # Base de datos (generada)
├── src/
│   ├── __init__.py
│   ├── db.py                   # Funciones de conexión DuckDB
│   ├── quality.py              # Validaciones de datos
│   ├── utils/
│   │   └── sql_loader.py       # Carga SQL desde archivos
│   ├── ingestion/              # Capa 1: Raw
│   │   ├── loader.py
│   │   └── sql/
│   │       └── ingest_csv.sql
│   ├── staging/                # Capa 2: Staging
│   │   ├── cleaner.py
│   │   └── sql/
│   │       └── clean_weather_data.sql
│   └── curated/                # Capa 3: Curated
│       ├── dimensional.py
│       └── sql/
│           ├── dim_location.sql
│           ├── dim_date.sql
│           └── weather_fact.sql
├── scripts/
│   └── run_pipeline.py         # Orquestador del pipeline
└── tests/
    └── __init__.py
```

## SQL Externalizado

Las queries SQL están separadas del código Python en archivos `.sql`:

```python
# Ejemplo de uso
from src.utils.sql_loader import load_sql_with_params

sql = load_sql_with_params(
    "sql/clean_weather_data.sql",
    source="raw.weather_readings",
    target="staging.weather_cleaned"
)
conn.execute(sql)
```

Los archivos SQL usan parámetros con formato `{param}`:

```sql
-- clean_weather_data.sql
CREATE OR REPLACE TABLE {target} AS
SELECT ... FROM {source}
```

## Modelo Dimensional

### curated.dim_location

Dimensión de ubicaciones geográficas (267 ubicaciones).

| Columna | Descripción |
|---------|-------------|
| `location_id` | PK surrogate |
| `country` | País |
| `location_name` | Ciudad |
| `latitude`, `longitude` | Coordenadas |
| `timezone` | Zona horaria |

### curated.dim_date

Dimensión de fechas con atributos derivados.

| Columna | Descripción |
|---------|-------------|
| `date_id` | PK (fecha) |
| `year`, `month`, `day` | Componentes |
| `day_of_week` | 0-6 |
| `season` | Winter/Spring/Summer/Autumn |
| `is_weekend` | Boolean |

### curated.weather_fact

Tabla de hechos con métricas meteorológicas.

| Columna | Descripción |
|---------|-------------|
| `location_id` | FK → dim_location |
| `date_id` | FK → dim_date |
| `observation_ts` | Timestamp completo |
| `temperature_celsius` | Temperatura |
| `humidity`, `wind_kph` | Métricas |
| `aq_epa_index` | Índice calidad aire |
| `aq_category` | Good/Moderate/Unhealthy/... |

## Validaciones

El pipeline incluye validaciones automáticas:

- ✓ `temperature_celsius` en rango [-50, 60]
- ✓ `humidity` en rango [0, 100]
- ✓ `location_name` sin nulos
- ✓ `last_updated` sin nulos
- ✓ Unicidad de `(location_name, last_updated)`

## Tests

```bash
uv run pytest
```

## Principios de Diseño

- **Funcional**: Solo funciones puras, sin clases
- **SQL First**: Preferir SQL sobre Pandas para transformaciones
- **Idempotente**: Pipeline re-ejecutable sin efectos secundarios
- **Reproducible**: Entorno aislado con UV + lockfile
