-- Alertas por condiciones climáticas extremas
-- Temperatura extrema: < 0°C o > 40°C
-- Viento extremo: > 50 km/h
-- Visibilidad baja: < 2 km
SELECT 
    l.location_name,
    l.country,
    d.full_date,
    f.temperature_celsius,
    f.wind_kph,
    f.visibility_km,
    CASE 
        WHEN f.temperature_celsius < 0 THEN 'Temp. Extrema Fría'
        WHEN f.temperature_celsius > 40 THEN 'Temp. Extrema Caliente'
        WHEN f.wind_kph > 50 THEN 'Viento Extremo'
        WHEN f.visibility_km < 2 THEN 'Visibilidad Baja'
    END as alert_type
FROM curated.weather_fact f
JOIN curated.dim_location l ON f.location_id = l.location_id
JOIN curated.dim_date d ON f.date_id = d.date_id
WHERE 
    f.temperature_celsius < 0 
    OR f.temperature_celsius > 40
    OR f.wind_kph > 50
    OR f.visibility_km < 2
ORDER BY d.full_date DESC, l.country, l.location_name