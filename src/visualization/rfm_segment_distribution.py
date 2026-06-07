import matplotlib.pyplot as plt
import pandas as pd

# =====================================================
# DATA
# =====================================================

segments = [
    "General Customers",
    "At Risk Customers",
    "Loyal Customers",
    "Potential Loyalists"
]

counts = [
    101696,
    94311,
    87935,
    78954
]

# =====================================================
# DATAFRAME
# =====================================================

df = pd.DataFrame({
    "segment": segments,
    "count": counts
})

total_customers = df["count"].sum()

df["percentage"] = (
    df["count"] / total_customers * 100
)

df = df.sort_values(
    "count",
    ascending=False
)

# =====================================================
# PLOT
# =====================================================

plt.figure(figsize=(10, 6))

bars = plt.bar(
    df["segment"],
    df["count"]
)

plt.title(
    "Customer Distribution by RFM Segment"
)

plt.xlabel(
    "Customer Segment"
)

plt.ylabel(
    "Number of Customers"
)

plt.xticks(rotation=15)

# =====================================================
# LABELS
# =====================================================

for bar, pct in zip(
    bars,
    df["percentage"]
):
    height = bar.get_height()

    plt.text(
        bar.get_x() + bar.get_width()/2,
        height,
        f"{int(height):,}\n({pct:.1f}%)",
        ha="center",
        va="bottom"
    )

# =====================================================
# SAVE
# =====================================================

plt.tight_layout()

plt.savefig(
    "reports/figures/rfm_segment_distribution.png",
    dpi=300
)

print(
    "RFM segment chart saved."
)