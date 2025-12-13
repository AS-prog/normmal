"""Módulo transformations.py - Funciones de transformación de datos."""

import duckdb


def clean_weather_data(
    conn: duckdb.DuckDBPyConnection,
    source: str = "raw.weather_readings",
    target: str = "staging.weather_cleaned"
) -> int:
    """
    Limpia datos meteorológicos: raw → staging.
    
    Transformaciones:
    - Parseo de last_updated a TIMESTAMP
    - Normalización de condition_text (primera mayúscula)
    - Renombrado de columnas con caracteres especiales
    - Deduplicación por location_name + last_updated
    
    Args:
        conn: Conexión a DuckDB.
        source: Tabla origen.
        target: Tabla destino.
    
    Returns:
        Filas procesadas.
    """
    conn.execute(f"""
        CREATE OR REPLACE TABLE {target} AS
        WITH deduplicated AS (
            SELECT 
                *,
                ROW_NUMBER() OVER (
                    PARTITION BY location_name, last_updated 
                    ORDER BY last_updated_epoch DESC
                ) as rn
            FROM {source}
        )
        SELECT
            country,
            location_name,
            latitude,
            longitude,
            timezone,
            CAST(last_updated AS TIMESTAMP) AS last_updated,
            temperature_celsius,
            feels_like_celsius,
            -- Normalizar texto: primera mayúscula, resto minúscula
            CONCAT(
                UPPER(SUBSTR(TRIM(condition_text), 1, 1)),
                LOWER(SUBSTR(TRIM(condition_text), 2))
            ) AS condition_text,
            wind_kph,
            wind_degree,
            wind_direction,
            gust_kph,
            pressure_mb,
            precip_mm,
            humidity,
            cloud,
            visibility_km,
            uv_index,
            air_quality_Carbon_Monoxide AS aq_carbon_monoxide,
            air_quality_Ozone AS aq_ozone,
            air_quality_Nitrogen_dioxide AS aq_nitrogen_dioxide,
            air_quality_Sulphur_dioxide AS aq_sulphur_dioxide,
            "air_quality_PM2.5" AS aq_pm25,
            air_quality_PM10 AS aq_pm10,
            "air_quality_us-epa-index" AS aq_epa_index,
            sunrise,
            sunset,
            moon_phase,
            moon_illumination
        FROM deduplicated
        WHERE rn = 1
    """)
    
    return conn.execute(f"SELECT COUNT(*) FROM {target}").fetchone()[0]


def create_dim_location(
    conn: duckdb.DuckDBPyConnection,
    source: str = "staging.weather_cleaned"
) -> int:
    """
    Crea dimensión de ubicaciones.
    
    Args:
        conn: Conexión a DuckDB.
        source: Tabla origen en staging.
    
    Returns:
        Filas en la dimensión.
    """
    conn.execute(f"""
        CREATE OR REPLACE TABLE curated.dim_location AS
        SELECT 
            ROW_NUMBER() OVER (ORDER BY location_name) AS location_id,
            country,
            location_name,
            FIRST(latitude) AS latitude,
            FIRST(longitude) AS longitude,
            FIRST(timezone) AS timezone
        FROM {source}
        GROUP BY country, location_name
    """)
    return conn.execute("SELECT COUNT(*) FROM curated.dim_location").fetchone()[0]


def create_dim_date(
    conn: duckdb.DuckDBPyConnection,
    source: str = "staging.weather_cleaned"
) -> int:
    """
    Crea dimensión de fechas.
    
    Args:
        conn: Conexión a DuckDB.
        source: Tabla origen en staging.
    
    Returns:
        Filas en la dimensión.
    """
    conn.execute(f"""
        CREATE OR REPLACE TABLE curated.dim_date AS
        SELECT DISTINCT
            CAST(last_updated AS DATE) AS date_id,
            CAST(last_updated AS DATE) AS full_date,
            EXTRACT(YEAR FROM last_updated) AS year,
            EXTRACT(MONTH FROM last_updated) AS month,
            EXTRACT(DAY FROM last_updated) AS day,
            EXTRACT(DOW FROM last_updated) AS day_of_week,
            EXTRACT(WEEK FROM last_updated) AS week_of_year,
            CASE 
                WHEN EXTRACT(MONTH FROM last_updated) IN (12, 1, 2) THEN 'Winter'
                WHEN EXTRACT(MONTH FROM last_updated) IN (3, 4, 5) THEN 'Spring'
                WHEN EXTRACT(MONTH FROM last_updated) IN (6, 7, 8) THEN 'Summer'
                ELSE 'Autumn'
            END AS season,
            CASE 
                WHEN EXTRACT(DOW FROM last_updated) IN (0, 6) THEN TRUE
                ELSE FALSE
            END AS is_weekend
        FROM {source}
    """)
    return conn.execute("SELECT COUNT(*) FROM curated.dim_date").fetchone()[0]


def create_weather_fact(
    conn: duckdb.DuckDBPyConnection,
    source: str = "staging.weather_cleaned"
) -> int:
    """
    Crea tabla de hechos meteorológicos.
    
    Args:
        conn: Conexión a DuckDB.
        source: Tabla origen en staging.
    
    Returns:
        Filas en la fact table.
    """
    conn.execute(f"""
        CREATE OR REPLACE TABLE curated.weather_fact AS
        SELECT
            l.location_id,
            CAST(w.last_updated AS DATE) AS date_id,
            w.last_updated AS observation_ts,
            EXTRACT(HOUR FROM w.last_updated) AS hour_of_day,
            w.temperature_celsius,
            w.feels_like_celsius,
            w.temperature_celsius - w.feels_like_celsius AS temp_feels_diff,
            w.condition_text,
            w.wind_kph,
            w.wind_degree,
            w.wind_direction,
            w.gust_kph,
            w.pressure_mb,
            w.precip_mm,
            w.humidity,
            w.cloud,
            w.visibility_km,
            w.uv_index,
            w.aq_carbon_monoxide,
            w.aq_ozone,
            w.aq_nitrogen_dioxide,
            w.aq_sulphur_dioxide,
            w.aq_pm25,
            w.aq_pm10,
            w.aq_epa_index,
            CASE w.aq_epa_index
                WHEN 1 THEN 'Good'
                WHEN 2 THEN 'Moderate'
                WHEN 3 THEN 'Unhealthy for Sensitive'
                WHEN 4 THEN 'Unhealthy'
                WHEN 5 THEN 'Very Unhealthy'
                WHEN 6 THEN 'Hazardous'
                ELSE 'Unknown'
            END AS aq_category,
            w.sunrise,
            w.sunset,
            w.moon_phase,
            w.moon_illumination
        FROM {source} w
        JOIN curated.dim_location l 
            ON w.location_name = l.location_name 
            AND w.country = l.country
    """)
    return conn.execute("SELECT COUNT(*) FROM curated.weather_fact").fetchone()[0]


def run_transformations(conn: duckdb.DuckDBPyConnection) -> dict[str, int]:
    """
    Ejecuta todas las transformaciones en orden.
    
    Flujo: raw → staging → curated
    
    Args:
        conn: Conexión a DuckDB.
    
    Returns:
        Dict con nombre de tabla y cantidad de filas.
    """
    return {
        "staging.weather_cleaned": clean_weather_data(conn),
        "curated.dim_location": create_dim_location(conn),
        "curated.dim_date": create_dim_date(conn),
        "curated.weather_fact": create_weather_fact(conn),
    }
