from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("Check Customer Count") \
    .getOrCreate()

df = spark.read.parquet(
    "data/processed/customer_features.parquet"
)

print("Total customers:")
print(df.count())