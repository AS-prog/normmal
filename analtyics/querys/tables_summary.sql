SELECT 
    schema_name,
    table_name,
    estimated_size as num_rows
FROM duckdb_tables()
WHERE schema_name IN ('raw', 'staging', 'curated')
ORDER BY schema_name, table_name