from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    sum,
    avg,
    max,
    min,
    when,
    datediff,
    lit,
    date_format,
    countDistinct
)
from pyspark.sql.window import Window

# =====================================================
# START SPARK SESSION
# =====================================================

spark = SparkSession.builder \
    .appName("Customer Feature Engineering") \
    .config("spark.driver.memory", "6g") \
    .config("spark.executor.memory", "6g") \
    .config("spark.sql.shuffle.partitions", "16") \
    .config("spark.hadoop.fs.defaultFS", "file:///") \
    .getOrCreate()

print("Spark session started.")

# =====================================================
# LOAD DATASETS
# =====================================================

sales_df = spark.read.parquet(
    "data/filtered/sales_2years.parquet"
)

items_df = spark.read.csv(
    "data/raw/full/items.csv",
    header=True,
    inferSchema=True
)

print("Datasets loaded.")

# =====================================================
# JOIN SALES WITH ITEM PRICES
# =====================================================

df = sales_df.join(
    items_df.select("product_id", "unit_price", "category"),
    on="product_id",
    how="left"
)

print("Join completed.")

df = df.cache()

print("Caching dataframe...")
df.count()

print("Cache complete.")

# =====================================================
# CREATE CALCULATED REVENUE
# =====================================================

df = df.withColumn(
    "calculated_revenue",
    col("quantity") * col("unit_price")
)

# =====================================================
# CREATE ORDER-LEVEL METRICS
# =====================================================

# invoice_metrics = df.groupBy(
#     "invoice_id",
#     "customer_id"
# ).agg(
#     sum("calculated_revenue").alias("invoice_total"),
#     sum("quantity").alias("total_items"),
#     # countDistinct("product_id").alias("unique_products")
# )

# =====================================================
# CUSTOMER-LEVEL AGGREGATION
# =====================================================

customer_features = df.groupBy("customer_id").agg(

    # Monetary
    sum("calculated_revenue").alias("total_revenue"),

    avg("calculated_revenue").alias("avg_transaction_value"),

    # Frequency
    countDistinct("invoice_id").alias("transaction_count"),

    # Product behavior
    # countDistinct("product_id").alias("unique_products_purchased"),

    sum("quantity").alias("total_quantity"),

    # Temporal
    max("invoice_date").alias("last_purchase_date"),

    min("invoice_date").alias("first_purchase_date")
)

# =====================================================
# RECENCY FEATURE
# =====================================================

max_date = df.agg(
    max("invoice_date")
).collect()[0][0]

customer_features = customer_features.withColumn(
    "recency_days",
    datediff(
        lit(max_date),
        col("last_purchase_date")
    )
)

# =====================================================
# CUSTOMER LIFETIME
# =====================================================

customer_features = customer_features.withColumn(
    "customer_lifetime_days",
    datediff(
        col("last_purchase_date"),
        col("first_purchase_date")
    )
)

# =====================================================
# CHURN LABEL
# =====================================================

customer_features = customer_features.withColumn(
    "churned",
    when(
        col("recency_days") > 180,
        1
    ).otherwise(0)
)

# =====================================================
# COHORT MONTH
# =====================================================

customer_features = customer_features.withColumn(
    "cohort_month",
    date_format(
        col("first_purchase_date"),
        "yyyy-MM"
    )
)

# =====================================================
# SAVE OUTPUT
# =====================================================

customer_features.write.mode("overwrite").parquet(
    "data/processed/customer_features.parquet"
)

print("Customer features saved successfully.")

# =====================================================
# SHOW SAMPLE
# =====================================================

customer_features.show(10)

print("Feature engineering pipeline complete.")