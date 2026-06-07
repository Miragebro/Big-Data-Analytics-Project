from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("RFM Distribution") \
    .getOrCreate()

df = spark.read.parquet(
    "data/processed/rfm_segments.parquet"
)

distribution = df.groupBy(
    "customer_segment"
).count()

distribution.show(truncate=False)