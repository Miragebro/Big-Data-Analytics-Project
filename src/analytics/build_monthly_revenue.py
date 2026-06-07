from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    sum,
    date_format
)

spark = (
    SparkSession.builder
    .appName("Monthly Revenue")
    .getOrCreate()
)

sales = spark.read.parquet(
    "data/filtered/sales_2years.parquet"
)

items = spark.read.csv(
    "data/raw/full/items.csv",
    header=True,
    inferSchema=True
)

df = sales.join(
    items.select(
        "product_id",
        "unit_price",
        "category"
    ),
    on="product_id",
    how="left"
)

df = df.withColumn(
    "revenue_calc",
    col("quantity") * col("unit_price")
)

df = df.withColumn(
    "month",
    date_format(
        col("invoice_date"),
        "yyyy-MM"
    )
)

monthly_revenue = (
    df.groupBy(
        "month",
        "category"
    )
    .agg(
        sum("revenue_calc").alias(
            "revenue"
        )
    )
)

monthly_revenue.write.mode(
    "overwrite"
).parquet(
    "data/dashboard/monthly_revenue.parquet"
)

print("Monthly revenue saved.")