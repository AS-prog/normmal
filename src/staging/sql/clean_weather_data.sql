-- clean_weather_data.sql
-- Limpia y normaliza datos meteorológicos: raw → staging
-- Params: {source}, {target}
-- 
-- Transformaciones:
-- - Parseo de last_updated a TIMESTAMP
-- - Normalización de condition_text (primera mayúscula)
-- - Renombrado de columnas con caracteres especiales
-- - Deduplicación por location_name + last_updated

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
