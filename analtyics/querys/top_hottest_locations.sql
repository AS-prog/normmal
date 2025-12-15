-- Top 10 ubicaciones más cálidas (promedio general)
SELECT 
    l.location_name,
    l.country,
    COUNT(*) as num_readings,
    ROUND(AVG(f.temperature_celsius), 2) as avg_temp,
    ROUND(MAX(f.temperature_celsius), 2) as max_temp_recorded
FROM curated.weather_fact f
JOIN curated.dim_location l ON f.location_id = l.location_id
GROUP BY l.location_name, l.country
ORDER BY avg_temp DESC
LIMIT 10