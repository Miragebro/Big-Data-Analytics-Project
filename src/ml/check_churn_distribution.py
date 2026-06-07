from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("Check Churn Distribution")
    .config(
        "spark.hadoop.fs.defaultFS",
        "hdfs://namenode:9000"
    )
    .getOrCreate()
)

df = spark.read.parquet(
    "hdfs://namenode:9000/crm_project/processed/customer_features.parquet"
)

df.groupBy("churned").count().show()

spark.stop()