import matplotlib.pyplot as plt

features = [
    "customer_lifetime_days",
    "avg_transaction_value",
    "total_revenue",
    "total_quantity",
    "transaction_count"
]

importance = [
    0.5211,
    0.2407,
    0.1580,
    0.0465,
    0.0337
]

plt.figure(figsize=(10, 6))

import pandas as pd

df = pd.DataFrame({
    "Feature": features,
    "Importance": importance
})

df = df.sort_values(
    "Importance",
    ascending=True
)

plt.barh(
    df["Feature"],
    df["Importance"]
)

plt.xlabel("Importance Score")
plt.ylabel("Feature")

plt.title("Random Forest Feature Importance")

plt.tight_layout()

plt.savefig(
    "reports/figures/feature_importance.png",
    dpi=300
)

print("Feature importance chart saved.")