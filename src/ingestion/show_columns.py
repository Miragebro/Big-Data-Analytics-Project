import duckdb

con = duckdb.connect()

columns = con.execute("""
DESCRIBE
SELECT *
FROM read_parquet(
    'data/filtered/sales_2years.parquet'
)
""").fetchdf()

print(columns)