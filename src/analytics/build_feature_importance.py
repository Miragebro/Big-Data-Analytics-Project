import pandas as pd

importance = pd.DataFrame({
    "feature":[
        "customer_lifetime_days",
        "avg_transaction_value",
        "total_revenue",
        "total_quantity",
        "transaction_count"
    ],
    "importance":[
        0.5211,
        0.2407,
        0.1580,
        0.0465,
        0.0337
    ]
})

importance.to_parquet(
    "data/dashboard/feature_importance.parquet",
    index=False
)