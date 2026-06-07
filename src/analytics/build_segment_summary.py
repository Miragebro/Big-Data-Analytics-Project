import pandas as pd

# =====================================================
# LOAD CUSTOMER SEGMENTS
# =====================================================

df = pd.read_parquet(
    "data/processed/customer_segments.parquet"
)

# =====================================================
# AGGREGATION
# =====================================================

summary = (
    df["customer_segment"]
    .value_counts()
    .reset_index()
)

summary.columns = [
    "segment",
    "count"
]

summary["percentage"] = (
    summary["count"]
    /
    summary["count"].sum()
    * 100
)

# =====================================================
# CREATE DASHBOARD FOLDER
# =====================================================

import os

os.makedirs(
    "data/dashboard",
    exist_ok=True
)

# =====================================================
# SAVE
# =====================================================

summary.to_parquet(
    "data/dashboard/segment_summary.parquet",
    index=False
)

print("\nSegment Summary:")
print(summary)

print(
    "\nSaved to:"
)

print(
    "data/dashboard/segment_summary.parquet"
)