import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# =====================================================
# LOAD DATA
# =====================================================

df = pd.read_parquet(
    "data/processed/cohort_retention.parquet"
)

# =====================================================
# CONVERT TO DATES
# =====================================================

df["cohort_month"] = pd.to_datetime(
    df["cohort_month"]
)

df["purchase_month"] = pd.to_datetime(
    df["purchase_month"]
)

# =====================================================
# CALCULATE COHORT INDEX
# =====================================================

df["cohort_index"] = (
    (df["purchase_month"].dt.year - df["cohort_month"].dt.year) * 12
    +
    (df["purchase_month"].dt.month - df["cohort_month"].dt.month)
)

# =====================================================
# INITIAL COHORT SIZE
# =====================================================

cohort_size = (
    df[df["cohort_index"] == 0]
    [["cohort_month", "active_customers"]]
    .rename(
        columns={
            "active_customers": "cohort_size"
        }
    )
)

# =====================================================
# MERGE COHORT SIZE
# =====================================================

df = df.merge(
    cohort_size,
    on="cohort_month",
    how="left"
)

# =====================================================
# RETENTION RATE
# =====================================================

df["retention_rate"] = (
    df["active_customers"]
    /
    df["cohort_size"]
) * 100

# =====================================================
# PIVOT TABLE
# =====================================================

retention_matrix = df.pivot_table(
    index="cohort_month",
    columns="cohort_index",
    values="retention_rate"
)

# =====================================================
# FORMAT INDEX
# =====================================================

retention_matrix.index = (
    retention_matrix.index.strftime("%Y-%m")
)

# =====================================================
# PLOT
# =====================================================

plt.figure(figsize=(14, 8))

sns.heatmap(
    retention_matrix,
    annot=True,
    fmt=".1f",
    cmap="Blues"
)

plt.title(
    "Customer Cohort Retention Heatmap (%)"
)

plt.xlabel(
    "Months Since First Purchase"
)

plt.ylabel(
    "Cohort Month"
)

plt.tight_layout()

plt.savefig(
    "reports/figures/cohort_retention_heatmap.png",
    dpi=300
)

print(
    "Cohort retention heatmap saved."
)