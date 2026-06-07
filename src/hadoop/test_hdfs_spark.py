from pyspark.sql import SparkSession

# =====================================================
# CREATE SPARK SESSION
# =====================================================

spark = (
    SparkSession.builder
    .appName("HDFS Spark Test")

    .config(
        "spark.hadoop.fs.defaultFS",
        "hdfs://namenode:9000"
    )

    .getOrCreate()
)

print("Spark session started.")

# =====================================================
# READ CUSTOMER FEATURES FROM HDFS
# =====================================================

customer_df = spark.read.parquet(
    "hdfs://namenode:9000/crm_project/processed/customer_features.parquet"
)

print("Customer features loaded from HDFS.")

# =====================================================
# SHOW SCHEMA
# =====================================================

print("\nSchema:")
customer_df.printSchema()

# =====================================================
# SHOW SAMPLE ROWS
# =====================================================

print("\nSample rows:")
customer_df.show(10)

# =====================================================
# COUNT ROWS
# =====================================================

total_rows = customer_df.count()

print(f"\nTotal rows: {total_rows}")

# =====================================================
# STOP SESSION
# =====================================================

spark.stop()

print("\nSpark-HDFS integration successful.")