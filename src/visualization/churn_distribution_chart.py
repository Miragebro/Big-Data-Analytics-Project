import matplotlib.pyplot as plt

labels = ["Active", "Churned"]
counts = [303952, 58944]

plt.figure(figsize=(8,5))

bars = plt.bar(labels, counts)

plt.title("Customer Churn Distribution")
plt.ylabel("Number of Customers")

for bar in bars:
    height = bar.get_height()

    plt.text(
        bar.get_x() + bar.get_width()/2,
        height,
        f"{height:,}",
        ha="center",
        va="bottom"
    )

plt.tight_layout()

plt.savefig(
    "reports/figures/churn_distribution_bar.png",
    dpi=300
)

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("Churn Distribution")
    .getOrCreate()
)

df = spark.read.parquet(
    "data/processed/customer_features.parquet"
)

result = (
    df.groupBy("churned")
      .count()
      .orderBy("churned")
      .collect()
)

labels = [
    "Active\n(303,952)",
    "Churned\n(58,944)"
]

values = [
    result[0]["count"],
    result[1]["count"]
]

plt.figure(figsize=(8,8))

plt.pie(
    values,
    labels=labels,
    autopct="%1.1f%%"
)

plt.title("Customer Churn Distribution")

plt.savefig(
    "reports/figures/churn_distribution_pie.png",
    dpi=300,
    bbox_inches="tight"
)

spark.stop()

print("Chart saved.")