# 🎯 Ejercicio Técnico: Weather Data Analytics Pipeline

## Candidato: Andrés Sotelo
## Posición: Analista de Datos Senior
## Fecha: 15 Diciembre 2025

---

## 📋 Descripción del Proyecto

Este proyecto demuestra competencias avanzadas en ingeniería y análisis de datos mediante la construcción de un **pipeline ETL completo** y **notebooks de análisis** sobre datos meteorológicos globales.

### Objetivo
Diseñar e implementar un Data Warehouse analítico siguiendo las mejores prácticas de la industria, desde la ingesta de datos crudos hasta la generación de insights de negocio.

### Dataset
- **Fuente:** GlobalWeatherRepository.csv
- **Volumen:** 112,058 registros meteorológicos
- **Variables:** 41 columnas (30 numéricas, 11 categóricas)
- **Cobertura:** 211 países, 267 ubicaciones únicas
- **Periodo:** Mayo 2024 - Diciembre 2025 (~576 días)

---

## 🛠️ Stack Tecnológico

| Tecnología | Versión | Propósito |
|------------|---------|-----------|
| **Python** | 3.13.3 | Lenguaje principal |
| **UV** | 0.9.7 | Gestor de paquetes moderno |
| **DuckDB** | 1.4.3 | Data Warehouse embebido |
| **Pandas** | 2.3.3 | Manipulación de DataFrames |
| **Matplotlib/Seaborn** | 3.10.8 / 0.13.2 | Visualización |
| **Jupyter** | ipykernel 7.1.0 | Notebooks interactivos |

---

## 🏗️ Arquitectura del Proyecto

### Arquitectura Medallion (Raw → Staging → Curated)

```
┌─────────────────────────────────────────────────────────────────┐
│                    WEATHER DATA PIPELINE                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────┐      ┌──────────┐      ┌──────────┐               │
│  │   RAW   │ ───▶ │ STAGING  │ ───▶ │ CURATED  │               │
│  │  Layer  │      │  Layer   │      │  Layer   │               │
│  └─────────┘      └──────────┘      └──────────┘               │
│       │                │                  │                     │
│       ▼                ▼                  ▼                     │
│  weather_readings  weather_cleaned   dim_location              │
│  (112,058 rows)    (limpio)          dim_date                  │
│                                      weather_fact              │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Estructura de Directorios

```
normmal/
├── 📄 pyproject.toml          # Configuración UV y dependencias
├── 📄 uv.lock                 # Lockfile reproducible
├── 📄 README.md               # Documentación técnica del pipeline
├── 📄 EJERCICIO_TECNICO.md    # Este documento
│
├── 📁 data/
│   ├── raw/
│   │   └── GlobalWeatherRepository.csv
│   └── weather.duckdb         # Data Warehouse generado
│
├── 📁 src/                    # Código del pipeline ETL
│   ├── db.py                  # Conexión a DuckDB
│   ├── quality.py             # Validaciones de datos
│   ├── utils/
│   │   └── sql_loader.py      # Utilidad para cargar SQL
│   ├── ingestion/             # Capa RAW
│   │   ├── loader.py
│   │   └── sql/ingest_csv.sql
│   ├── staging/               # Capa STAGING
│   │   ├── cleaner.py
│   │   └── sql/clean_weather_data.sql
│   └── curated/               # Capa CURATED
│       ├── dimensional.py
│       └── sql/
│           ├── dim_location.sql
│           ├── dim_date.sql
│           └── weather_fact.sql
│
├── 📁 analtyics/              # Notebooks de análisis
│   ├── tools/                 # Módulo de utilidades
│   │   ├── __init__.py
│   │   └── functions.py       # get_connection, load_sql_file, run_query
│   ├── querys/                # SQL externalizado
│   │   ├── tables_summary.sql
│   │   ├── avg_temp_by_location_season.sql
│   │   ├── top_hottest_locations.sql
│   │   ├── aqi_by_region.sql
│   │   ├── precipitation_monthly.sql
│   │   └── extreme_conditions_alerts.sql
│   ├── eda_weather.ipynb      # Análisis Exploratorio (EDA)
│   └── business_metrics.ipynb # Métricas de Negocio
│
├── 📁 scripts/
│   └── run_pipeline.py        # Orquestador del pipeline
│
└── 📁 tests/
    └── __init__.py
```

---

## 🚀 Instalación y Configuración

### Prerrequisitos
- macOS, Linux o Windows con WSL
- Python 3.10 o superior
- Git

### Paso 1: Instalar UV (Gestor de Paquetes)

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Paso 2: Clonar el Repositorio

```bash
git clone <url-del-repositorio>
cd normmal
```

### Paso 3: Instalar Dependencias

```bash
# Sincronizar entorno virtual y dependencias
uv sync
```

Este comando:
- ✅ Crea un entorno virtual en `.venv/`
- ✅ Instala todas las dependencias del `pyproject.toml`
- ✅ Garantiza reproducibilidad con `uv.lock`

### Paso 4: Colocar el Dataset

```bash
# Asegurarse de que el CSV está en la ruta correcta
mkdir -p data/raw
# Copiar GlobalWeatherRepository.csv a data/raw/
```

---

## ▶️ Ejecución del Pipeline ETL

### Ejecutar Pipeline Completo

```bash
uv run python scripts/run_pipeline.py
```

**Output esperado:**
```
============================================================
Weather Data Pipeline - Iniciando
============================================================
Conectando a DuckDB: data/weather.duckdb
Ingestando: GlobalWeatherRepository.csv → raw.weather_readings
  → 112,058 filas cargadas
Limpiando: raw.weather_readings → staging.weather_cleaned
  → 112,058 filas procesadas
Creando modelo dimensional...
  → dim_location: 267 ubicaciones
  → dim_date: 576 fechas
  → weather_fact: 112,058 hechos
Ejecutando validaciones de calidad...
  ✓ 5/5 validaciones pasaron
============================================================
Pipeline completado exitosamente
============================================================
```

### Verificar Resultados

```bash
uv run python -c "
import duckdb
conn = duckdb.connect('data/weather.duckdb', read_only=True)
tables = ['raw.weather_readings', 'staging.weather_cleaned', 
          'curated.dim_location', 'curated.dim_date', 'curated.weather_fact']
for t in tables:
    count = conn.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]
    print(f'{t}: {count:,} filas')
"
```

---

## 📊 Ejecución de los Notebooks de Análisis

### Opción 1: VS Code (Recomendado)

1. Abrir VS Code en la carpeta del proyecto:
```bash
code .
```

2. Instalar la extensión de Jupyter si no está instalada

3. Abrir los notebooks:
   - `analtyics/eda_weather.ipynb` - Análisis Exploratorio
   - `analtyics/business_metrics.ipynb` - Métricas de Negocio

4. Seleccionar el kernel: **Python 3.13.3 (.venv)**

5. Ejecutar todas las celdas: `Ctrl+Shift+Enter` o `Cmd+Shift+Enter`

### Opción 2: Jupyter Lab

```bash
# Instalar Jupyter Lab si es necesario
uv add jupyterlab

# Iniciar servidor
uv run jupyter lab

# Navegar a http://localhost:8888
# Abrir los notebooks en analtyics/
```

### Opción 3: Línea de Comandos (nbconvert)

```bash
# Ejecutar EDA notebook
uv run jupyter nbconvert --to notebook --execute analtyics/eda_weather.ipynb

# Ejecutar Business Metrics notebook
uv run jupyter nbconvert --to notebook --execute analtyics/business_metrics.ipynb
```

---

## 📈 Notebooks Incluidos

### 1. `eda_weather.ipynb` - Análisis Exploratorio de Datos

**Objetivo:** Comprender la estructura, calidad y patrones del dataset crudo.

**Secciones:**
1. Importar Librerías
2. Cargar Dataset
3. Exploración Inicial
4. Análisis de Valores Nulos
5. Estadísticas Descriptivas
6. Variables Categóricas
7. Variables Numéricas
8. Distribuciones
9. Matriz de Correlación
10. Análisis Temporal
11. Detección de Outliers
12. Resumen Ejecutivo

**Hallazgos Clave:**
- ✅ Dataset 100% completo (sin valores nulos)
- ⚠️ Valores centinela `-9999` en variables de calidad del aire
- 🔥 Temperatura máxima registrada: 49.2°C
- ❄️ Temperatura mínima registrada: -24.9°C
- 📊 Correlaciones perfectas entre conversiones de unidades (°C/°F, km/miles)

---

### 2. `business_metrics.ipynb` - Métricas de Negocio

**Objetivo:** Generar KPIs y visualizaciones para toma de decisiones.

**Métricas Analizadas:**

| Métrica | Descripción | Insight |
|---------|-------------|---------|
| 🌡️ Temperatura | Por ubicación/temporada | Top: Ar Riyadh (45°C en verano) |
| 🌍 Calidad del Aire | AQI por región | 52.4% calidad "Good" |
| 🌧️ Precipitación | Patrones mensuales | 33.6% días con lluvia |
| ⚠️ Alertas Extremas | Condiciones peligrosas | 4,368 alertas detectadas |

**KPIs del Dashboard:**
- Temperatura promedio global: 22.32°C
- Lecturas con AQI: 112,058
- Precipitación promedio: 0.14 mm
- Alerta más frecuente: Temp. Extrema Fría (1,700 eventos)

---

## 🎨 Principios de Diseño Aplicados

### 1. Paradigma Funcional (Sin Clases)
```python
# ✅ Correcto: Funciones puras
def clean_weather_data(conn: duckdb.DuckDBPyConnection) -> None:
    sql = load_sql_with_params("sql/clean.sql", source="raw", target="staging")
    conn.execute(sql)

# ❌ Incorrecto: Clases
class WeatherCleaner:
    def __init__(self, conn): ...
```

### 2. SQL First (SQL Externalizado)
```python
# ✅ Correcto: SQL en archivos .sql
sql = load_sql_file("querys/avg_temp_by_location_season.sql")
df = run_query(conn, sql)

# ❌ Incorrecto: SQL embebido en Python
sql = f"""
    SELECT AVG(temp) FROM {table} 
    WHERE ...
"""
```

### 3. Separación de Responsabilidades
```
analtyics/
├── tools/functions.py    # Lógica de conexión y ejecución
├── querys/*.sql          # Queries SQL puras
└── *.ipynb               # Notebooks de presentación
```

### 4. Idempotencia
```sql
-- Todas las tablas usan CREATE OR REPLACE
CREATE OR REPLACE TABLE curated.weather_fact AS
SELECT ...
```

### 5. Reproducibilidad
```bash
# uv.lock garantiza versiones exactas
uv sync  # Siempre instala las mismas versiones
```

---

## 🧪 Validaciones de Calidad

El pipeline ejecuta automáticamente 5 validaciones:

| # | Validación | Query |
|---|------------|-------|
| 1 | Temperatura en rango [-50, 60] | `WHERE temp NOT BETWEEN -50 AND 60` |
| 2 | Humedad en rango [0, 100] | `WHERE humidity NOT BETWEEN 0 AND 100` |
| 3 | location_name no nulo | `WHERE location_name IS NULL` |
| 4 | last_updated no nulo | `WHERE last_updated IS NULL` |
| 5 | Unicidad por location + timestamp | `GROUP BY HAVING COUNT(*) > 1` |

---

## 📝 Comandos Útiles

```bash
# Sincronizar dependencias
uv sync

# Ejecutar pipeline ETL
uv run python scripts/run_pipeline.py

# Ejecutar tests
uv run pytest

# Abrir VS Code
code .

# Iniciar Jupyter Lab
uv run jupyter lab

# Consulta rápida a DuckDB
uv run python -c "
import duckdb
conn = duckdb.connect('data/weather.duckdb', read_only=True)
print(conn.execute('SELECT * FROM curated.weather_fact LIMIT 5').fetchdf())
"

# Ver estructura de tablas
uv run python -c "
import duckdb
conn = duckdb.connect('data/weather.duckdb', read_only=True)
print(conn.execute('DESCRIBE curated.weather_fact').fetchdf())
"
```

---

## 🏆 Competencias Demostradas

### Ingeniería de Datos
- ✅ Diseño de arquitectura Medallion (Raw/Staging/Curated)
- ✅ Modelado dimensional (Star Schema)
- ✅ Pipeline ETL idempotente y reproducible
- ✅ Validaciones de calidad de datos

### Análisis de Datos
- ✅ EDA completo con visualizaciones
- ✅ Análisis estadístico descriptivo
- ✅ Detección de outliers y anomalías
- ✅ Generación de KPIs de negocio

### Desarrollo de Software
- ✅ Python con paradigma funcional
- ✅ SQL avanzado (CTEs, Window Functions, CASE)
- ✅ Gestión de dependencias con UV
- ✅ Código modular y mantenible

### Herramientas
- ✅ DuckDB para analytics embebido
- ✅ Jupyter Notebooks para presentación
- ✅ Git para control de versiones
- ✅ Documentación técnica clara

---

## 📞 Contacto

**Andrés Sotelo**  
Candidato a Analista de Datos Senior

---

*Proyecto desarrollado como ejercicio técnico de entrevista*  
*Stack: Python 3.13.3 + DuckDB 1.4.3 + UV 0.9.7*
