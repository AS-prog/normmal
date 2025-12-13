-- ingest_csv.sql
-- Carga un CSV a una tabla DuckDB
-- Params: {target}, {csv_path}

CREATE OR REPLACE TABLE {target} AS
SELECT * FROM read_csv_auto('{csv_path}', header=true)
