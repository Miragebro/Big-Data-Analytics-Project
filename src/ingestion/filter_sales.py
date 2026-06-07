import duckdb
import os

# ======================================================
# CREATE REQUIRED FOLDERS
# ======================================================

os.makedirs("data/filtered", exist_ok=True)
os.makedirs("data/sample", exist_ok=True)

# ======================================================
# CONNECT TO DUCKDB
# ======================================================

con = duckdb.connect()

print("DuckDB connected.")

# ======================================================
# CHECK SALES DATASET SCHEMA
# ======================================================

print("Inspecting schema...")

schema = con.execute("""
DESCRIBE
SELECT *
FROM read_csv_auto(
    'data/raw/full/sales.csv'
)
""").fetchdf()

print(schema)

# ======================================================
# FILTER LAST 2 YEARS
# ======================================================

print("Filtering last 2 years of transactions...")

con.execute("""
COPY (
    SELECT *
    FROM read_csv_auto(
        'data/raw/full/sales.csv'
    )
    WHERE invoice_date >= '2024-01-01'
)
TO 'data/filtered/sales_2years.csv'
WITH (
    HEADER,
    DELIMITER ','
);
""")

print("Filtered CSV created.")

# ======================================================
# CONVERT FILTERED CSV TO PARQUET
# ======================================================

print("Converting to Parquet format...")

con.execute("""
COPY (
    SELECT *
    FROM read_csv_auto(
        'data/filtered/sales_2years.csv'
    )
)
TO 'data/filtered/sales_2years.parquet'
(FORMAT PARQUET);
""")

print("Parquet conversion complete.")

# ======================================================
# CREATE SAMPLE DATASET
# ======================================================

print("Creating development sample dataset...")

con.execute("""
COPY (
    SELECT *
    FROM read_parquet(
        'data/filtered/sales_2years.parquet'
    )
    LIMIT 100000
)
TO 'data/sample/sample_100k.parquet'
(FORMAT PARQUET);
""")

print("Sample dataset created.")

# ======================================================
# VERIFY FINAL ROW COUNT
# ======================================================

result = con.execute("""
SELECT COUNT(*)
FROM read_parquet(
    'data/filtered/sales_2years.parquet'
)
""").fetchone()

print(f"Final filtered row count: {result[0]}")

print("Pipeline complete.")