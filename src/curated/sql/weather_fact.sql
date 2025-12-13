-- weather_fact.sql
-- Crea tabla de hechos meteorológicos
-- Params: {source}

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
