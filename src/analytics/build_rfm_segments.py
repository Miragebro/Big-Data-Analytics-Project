import pandas as pd

df = pd.read_parquet(
    "data/processed/customer_features.parquet"
)

# =========================
# R SCORE
# =========================

df["R_score"] = pd.qcut(
    df["recency_days"],
    4,
    labels=[4,3,2,1]
)

# =========================
# F SCORE
# =========================

df["F_score"] = pd.qcut(
    df["transaction_count"],
    4,
    labels=[1,2,3,4]
)

# =========================
# M SCORE
# =========================

df["M_score"] = pd.qcut(
    df["total_revenue"],
    4,
    labels=[1,2,3,4]
)

# =========================
# RFM SCORE
# =========================

df["RFM_score"] = (
    df["R_score"].astype(str)
    +
    df["F_score"].astype(str)
    +
    df["M_score"].astype(str)
)

# =========================
# SEGMENTATION
# =========================

def assign_segment(row):

    r = int(row["R_score"])
    f = int(row["F_score"])
    m = int(row["M_score"])

    if r >= 3 and f >= 3 and m >= 3:
        return "Loyal Customers"

    elif r >= 3 and (f >= 2 or m >= 2):
        return "Potential Loyalists"

    elif r <= 2:
        return "At Risk Customers"

    return "General Customers"


df["customer_segment"] = df.apply(
    assign_segment,
    axis=1
)

df.to_parquet(
    "data/dashboard/customer_segments.parquet",
    index=False
)

print("Customer segments saved.")
print(df["customer_segment"].value_counts())