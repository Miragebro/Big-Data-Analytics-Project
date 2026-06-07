from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    date_format,
    sum,
    col
)

import pandas as pd
import matplotlib.pyplot as plt

# =====================================================
# SPARK SESSION
# =====================================================

spark = (
    SparkSession.builder
    .appName("Monthly Revenue Trend")
    .getOrCreate()
)

# =====================================================
# LOAD SALES DATA
# =====================================================

sales_df = spark.read.parquet(
    "data/filtered/sales_2years.parquet"
)

items_df = spark.read.csv(
    "data/raw/full/items.csv",
    header=True,
    inferSchema=True
)

# =====================================================
# JOIN PRICE
# =====================================================

df = sales_df.join(
    items_df.select(
        "product_id",
        "unit_price"
    ),
    on="product_id",
    how="left"
)

# =====================================================
# REVENUE
# =====================================================

df = df.withColumn(
    "revenue",
    col("quantity") * col("unit_price")
)

# =====================================================
# MONTHLY AGGREGATION
# =====================================================

monthly = (
    df
    .withColumn(
        "month",
        date_format(
            "invoice_date",
            "yyyy-MM"
        )
    )
    .groupBy("month")
    .agg(
        sum("revenue").alias("revenue")
    )
    .orderBy("month")
)

pdf = monthly.toPandas()

# =====================================================
# PLOT
# =====================================================

plt.figure(figsize=(12,6))

plt.plot(
    pdf["month"],
    pdf["revenue"],
    marker="o"
)

plt.title(
    "Monthly Revenue Trend"
)

plt.xlabel(
    "Month"
)

plt.ylabel(
    "Revenue"
)

plt.xticks(
    rotation=45
)

plt.tight_layout()

plt.savefig(
    "reports/figures/monthly_revenue_trend.png",
    dpi=300
)

spark.stop()

print("Monthly revenue chart saved.")