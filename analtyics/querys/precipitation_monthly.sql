-- Patrones de precipitación mensual
SELECT 
    d.month,
    COUNT(*) as total_readings,
    COUNT(CASE WHEN f.precip_mm > 0 THEN 1 END) as rainy_readings,
    ROUND(COUNT(CASE WHEN f.precip_mm > 0 THEN 1 END) * 100.0 / COUNT(*), 2) as rainy_percentage,
    ROUND(AVG(f.precip_mm), 2) as avg_precipitation_mm,
    ROUND(MAX(f.precip_mm), 2) as max_precipitation_mm,
    ROUND(SUM(f.precip_mm), 2) as total_precipitation_mm
FROM curated.weather_fact f
JOIN curated.dim_date d ON f.date_id = d.date_id
GROUP BY d.month
ORDER BY d.month