SELECT 
    d.is_weekend,
    COUNT(*) as readings,
    ROUND(AVG(f.temperature_celsius), 2) as avg_temp,
    ROUND(AVG(f.humidity), 2) as avg_humidity,
    ROUND(AVG(f.feels_like_celsius), 2) as avg_feels_like
FROM curated.weather_fact f
JOIN curated.dim_date d ON f.date_id = d.date_id
GROUP BY d.is_weekend