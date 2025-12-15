SELECT 
    f.condition_text,
    COUNT(*) as count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) as percentage
FROM curated.weather_fact f
GROUP BY f.condition_text
ORDER BY count DESC
LIMIT 15