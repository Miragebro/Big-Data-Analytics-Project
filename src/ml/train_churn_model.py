from pyspark.sql import SparkSession

from pyspark.ml.feature import VectorAssembler
from pyspark.ml.classification import RandomForestClassifier

from pyspark.ml.evaluation import (
    BinaryClassificationEvaluator,
    MulticlassClassificationEvaluator
)

# =====================================================
# SPARK SESSION
# =====================================================

spark = (
    SparkSession.builder
    .appName("Customer Churn Prediction")
    .config(
        "spark.hadoop.fs.defaultFS",
        "hdfs://namenode:9000"
    )
    .getOrCreate()
)

print("Spark session started.")

# =====================================================
# LOAD DATA
# =====================================================

df = spark.read.parquet(
    "hdfs://namenode:9000/crm_project/processed/customer_features.parquet"
)

print(f"Rows loaded: {df.count()}")

# =====================================================
# SELECT FEATURES
# =====================================================

feature_columns = [
    "total_revenue",
    "avg_transaction_value",
    "transaction_count",
    "total_quantity",
    "customer_lifetime_days"
]

assembler = VectorAssembler(
    inputCols=feature_columns,
    outputCol="features"
)

df = assembler.transform(df)

# =====================================================
# FINAL DATASET
# =====================================================

model_df = df.select(
    "features",
    df.churned.alias("label")
)

# =====================================================
# TRAIN TEST SPLIT
# =====================================================

train_df, test_df = model_df.randomSplit(
    [0.8, 0.2],
    seed=42
)

print(f"Train rows: {train_df.count()}")
print(f"Test rows: {test_df.count()}")

# =====================================================
# RANDOM FOREST
# =====================================================

rf = RandomForestClassifier(
    labelCol="label",
    featuresCol="features",
    numTrees=100,
    maxDepth=10,
    seed=42
)

model = rf.fit(train_df)

print("Model training completed.")

# =====================================================
# PREDICTIONS
# =====================================================

predictions = model.transform(test_df)

# =====================================================
# EVALUATION
# =====================================================

accuracy_eval = MulticlassClassificationEvaluator(
    labelCol="label",
    predictionCol="prediction",
    metricName="accuracy"
)

f1_eval = MulticlassClassificationEvaluator(
    labelCol="label",
    predictionCol="prediction",
    metricName="f1"
)

precision_eval = MulticlassClassificationEvaluator(
    labelCol="label",
    predictionCol="prediction",
    metricName="weightedPrecision"
)

recall_eval = MulticlassClassificationEvaluator(
    labelCol="label",
    predictionCol="prediction",
    metricName="weightedRecall"
)

auc_eval = BinaryClassificationEvaluator(
    labelCol="label",
    rawPredictionCol="rawPrediction",
    metricName="areaUnderROC"
)

accuracy = accuracy_eval.evaluate(predictions)
f1 = f1_eval.evaluate(predictions)
precision = precision_eval.evaluate(predictions)
recall = recall_eval.evaluate(predictions)
auc = auc_eval.evaluate(predictions)

print("\n========== MODEL RESULTS ==========")
print(f"Accuracy : {accuracy:.4f}")
print(f"Precision: {precision:.4f}")
print(f"Recall   : {recall:.4f}")
print(f"F1 Score : {f1:.4f}")
print(f"ROC AUC  : {auc:.4f}")

# =====================================================
# FEATURE IMPORTANCE
# =====================================================

print("\n========== FEATURE IMPORTANCE ==========")

importance = model.featureImportances

for col, score in zip(feature_columns, importance):
    print(f"{col:25s} {score:.4f}")
    
# =====================================================
# SAVE MODEL
# =====================================================

model.write().overwrite().save(
    "/app/ml/models/churn_rf_model_final"
)

print("Model saved successfully.")

spark.stop()