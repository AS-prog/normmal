SELECT 
    l.location_name,
    l.country,
    ROUND(AVG(f.temperature_celsius), 2) as avg_temp,
    ROUND(MAX(f.temperature_celsius), 2) as max_temp,
    COUNT(*) as num_readings
FROM curated.weather_fact f
JOIN curated.dim_location l ON f.location_id = l.location_id
GROUP BY l.location_name, l.country
ORDER BY avg_temp DESC
LIMIT 10