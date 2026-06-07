import duckdb

con = duckdb.connect()

# Show columns
columns = con.execute("""
DESCRIBE
SELECT *
FROM read_parquet(
    'data/filtered/sales_2years.parquet'
)
""").fetchdf()

print(columns)

# Count rows
count = con.execute("""
SELECT COUNT(*)
FROM read_parquet(
    'data/filtered/sales_2years.parquet'
)
""").fetchone()

print(f"Total rows: {count[0]}")