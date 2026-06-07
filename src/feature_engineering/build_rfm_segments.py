from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.window import Window

# =====================================================
# START SPARK SESSION
# =====================================================

spark = SparkSession.builder \
    .appName("RFM Segmentation") \
    .config("spark.driver.memory", "4g") \
    .config("spark.executor.memory", "4g") \
    .getOrCreate()

print("Spark session started.")

# =====================================================
# LOAD CUSTOMER FEATURES
# =====================================================

df = spark.read.parquet(
    "data/processed/customer_features.parquet"
)

print("Customer features loaded.")

# =====================================================
# R SCORE (LOWER RECENCY = BETTER)
# =====================================================

recency_window = Window.orderBy(col("recency_days").asc())

df = df.withColumn(
    "R_score",
    ntile(5).over(recency_window)
)

# =====================================================
# F SCORE (HIGHER FREQUENCY = BETTER)
# =====================================================

frequency_window = Window.orderBy(col("transaction_count").desc())

df = df.withColumn(
    "F_score",
    ntile(5).over(frequency_window)
)

# =====================================================
# M SCORE (HIGHER MONETARY = BETTER)
# =====================================================

monetary_window = Window.orderBy(col("total_revenue").desc())

df = df.withColumn(
    "M_score",
    ntile(5).over(monetary_window)
)

# =====================================================
# CREATE RFM SCORE
# =====================================================

df = df.withColumn(
    "RFM_score",
    concat(
        col("R_score"),
        col("F_score"),
        col("M_score")
    )
)

# =====================================================
# CUSTOMER SEGMENTATION RULES
# =====================================================

df = df.withColumn(
    "customer_segment",

    when(
        (col("R_score") >= 4) &
        (col("F_score") >= 4) &
        (col("M_score") >= 4),
        "Loyal Customers"
    )

    .when(
        (col("R_score") >= 3) &
        (col("F_score") >= 3),
        "Potential Loyalists"
    )

    .when(
        (col("R_score") <= 2) &
        (col("F_score") <= 2),
        "At Risk Customers"
    )

    .otherwise("General Customers")
)

# =====================================================
# SAVE OUTPUT
# =====================================================

df.write.mode("overwrite").parquet(
    "data/processed/rfm_segments.parquet"
)

print("RFM segmentation completed.")

# =====================================================
# SHOW SAMPLE
# =====================================================

df.select(
    "customer_id",
    "R_score",
    "F_score",
    "M_score",
    "RFM_score",
    "customer_segment"
).show(10)

print("RFM pipeline complete.")