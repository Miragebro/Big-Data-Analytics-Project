from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    min,
    date_format,
    countDistinct
)

# =====================================================
# START SPARK SESSION
# =====================================================

spark = SparkSession.builder \
    .appName("Cohort Retention Analysis") \
    .config("spark.driver.memory", "4g") \
    .config("spark.executor.memory", "4g") \
    .getOrCreate()

print("Spark session started.")

# =====================================================
# LOAD SALES DATA
# =====================================================

sales_df = spark.read.parquet(
    "data/filtered/sales_2years.parquet"
)

print("Sales dataset loaded.")

# =====================================================
# CREATE PURCHASE MONTH
# =====================================================

sales_df = sales_df.withColumn(
    "purchase_month",
    date_format(col("invoice_date"), "yyyy-MM")
)

# =====================================================
# FIND FIRST PURCHASE MONTH (COHORT)
# =====================================================

customer_cohort = sales_df.groupBy("customer_id").agg(
    min("purchase_month").alias("cohort_month")
)

# =====================================================
# JOIN COHORT BACK TO TRANSACTIONS
# =====================================================

cohort_df = sales_df.join(
    customer_cohort,
    on="customer_id",
    how="left"
)

# =====================================================
# COUNT ACTIVE CUSTOMERS PER MONTH
# =====================================================

retention_table = cohort_df.groupBy(
    "cohort_month",
    "purchase_month"
).agg(
    countDistinct("customer_id").alias("active_customers")
)

# =====================================================
# SAVE OUTPUT
# =====================================================

retention_table.write.mode("overwrite").parquet(
    "data/processed/cohort_retention.parquet"
)

print("Cohort retention dataset saved.")

# =====================================================
# SHOW SAMPLE
# =====================================================

retention_table.orderBy(
    "cohort_month",
    "purchase_month"
).show(20)

print("Cohort retention pipeline complete.")