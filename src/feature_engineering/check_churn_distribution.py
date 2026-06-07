from pyspark.sql import SparkSession
from pyspark.sql.functions import col

spark = SparkSession.builder \
    .appName("Check Churn Distribution") \
    .getOrCreate()

df = spark.read.parquet(
    "data/processed/customer_features.parquet"
)

distribution = df.groupBy("churned").count()

distribution.show()