import pandas as pd

df = pd.read_parquet(
    "data/processed/customer_features.parquet"
)

summary = pd.DataFrame({
    "status":[
        "Aktif",
        "Churn"
    ],
    "count":[
        (df["churned"]==0).sum(),
        (df["churned"]==1).sum()
    ]
})

summary["percentage"] = (
    summary["count"]
    /
    summary["count"].sum()
    * 100
)

summary.to_parquet(
    "data/dashboard/churn_summary.parquet",
    index=False
)

