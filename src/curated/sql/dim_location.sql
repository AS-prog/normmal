-- dim_location.sql
-- Crea dimensión de ubicaciones geográficas
-- Params: {source}

CREATE OR REPLACE TABLE curated.dim_location AS
SELECT 
    ROW_NUMBER() OVER (ORDER BY location_name) AS location_id,
    country,
    location_name,
    FIRST(latitude) AS latitude,
    FIRST(longitude) AS longitude,
    FIRST(timezone) AS timezone
FROM {source}
GROUP BY country, location_name
