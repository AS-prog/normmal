-- Temperatura promedio por ubicación y temporada
SELECT 
    l.location_name,
    l.country,
    d.season,
    COUNT(*) as num_readings,
    ROUND(AVG(f.temperature_celsius), 2) as avg_temp,
    ROUND(MIN(f.temperature_celsius), 2) as min_temp,
    ROUND(MAX(f.temperature_celsius), 2) as max_temp,
    ROUND(STDDEV(f.temperature_celsius), 2) as std_temp
FROM curated.weather_fact f
JOIN curated.dim_location l ON f.location_id = l.location_id
JOIN curated.dim_date d ON f.date_id = d.date_id
GROUP BY l.location_name, l.country, d.season
ORDER BY l.country, l.location_name, 
    CASE d.season 
        WHEN 'Winter' THEN 1
        WHEN 'Spring' THEN 2
        WHEN 'Summer' THEN 3
        WHEN 'Fall' THEN 4
    END