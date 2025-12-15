-- Índice de calidad del aire (AQI) por región
SELECT 
    l.country,
    f.aq_category,
    COUNT(*) as total_readings,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (PARTITION BY l.country), 2) as percentage,
    ROUND(AVG(f.aq_epa_index), 2) as avg_epa_index,
    ROUND(AVG(f.aq_pm25), 2) as avg_pm25,
    ROUND(AVG(f.aq_pm10), 2) as avg_pm10
FROM curated.weather_fact f
JOIN curated.dim_location l ON f.location_id = l.location_id
WHERE f.aq_category IS NOT NULL
GROUP BY l.country, f.aq_category
ORDER BY l.country, avg_epa_index DESC