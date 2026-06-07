import duckdb

con = duckdb.connect()

sample = con.execute("""
SELECT *
FROM read_parquet(
    'data/filtered/sales_2years.parquet'
)
LIMIT 5
""").fetchdf()

print(sample)