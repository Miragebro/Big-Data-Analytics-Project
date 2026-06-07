import pandas as pd

for f in [
    "data/dashboard/customer_segments.parquet",
    "data/dashboard/churn_summary.parquet",
    "data/dashboard/feature_importance.parquet",
    "data/dashboard/cohort_retention.parquet",
    "data/dashboard/monthly_revenue.parquet",
    "data/processed/customer_features.parquet",
    "data/processed/rfm_segments.parquet",
    "data/processed/monthly_revenue.parquet",
]:
    print("\n====================")
    print(f)
    df = pd.read_parquet(f)
    print(df.columns.tolist())
    print(df.head())