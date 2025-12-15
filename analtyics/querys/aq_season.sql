SELECT 
    d.season,
    f.aq_category,
    COUNT(*) as count,
    ROUND(AVG(f.aq_epa_index), 2) as avg_aqi
FROM curated.weather_fact f
JOIN curated.dim_date d ON f.date_id = d.date_id
GROUP BY d.season, f.aq_category
ORDER BY 
    CASE d.season 
        WHEN 'Winter' THEN 1
        WHEN 'Spring' THEN 2
        WHEN 'Summer' THEN 3
        WHEN 'Fall' THEN 4
    END,
    avg_aqi DESC