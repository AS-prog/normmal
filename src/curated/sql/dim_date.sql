-- dim_date.sql
-- Crea dimensión de fechas con atributos derivados
-- Params: {source}

CREATE OR REPLACE TABLE curated.dim_date AS
SELECT DISTINCT
    CAST(last_updated AS DATE) AS date_id,
    CAST(last_updated AS DATE) AS full_date,
    EXTRACT(YEAR FROM last_updated) AS year,
    EXTRACT(MONTH FROM last_updated) AS month,
    EXTRACT(DAY FROM last_updated) AS day,
    EXTRACT(DOW FROM last_updated) AS day_of_week,
    EXTRACT(WEEK FROM last_updated) AS week_of_year,
    CASE 
        WHEN EXTRACT(MONTH FROM last_updated) IN (12, 1, 2) THEN 'Winter'
        WHEN EXTRACT(MONTH FROM last_updated) IN (3, 4, 5) THEN 'Spring'
        WHEN EXTRACT(MONTH FROM last_updated) IN (6, 7, 8) THEN 'Summer'
        ELSE 'Autumn'
    END AS season,
    CASE 
        WHEN EXTRACT(DOW FROM last_updated) IN (0, 6) THEN TRUE
        ELSE FALSE
    END AS is_weekend
FROM {source}
