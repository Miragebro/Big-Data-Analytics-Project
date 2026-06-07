import streamlit as st
import pandas as pd
import plotly.express as px

st.title("Segmentasi Pelanggan")

# =====================================================
# LOAD DATA
# =====================================================

df = pd.read_parquet(
    "data/dashboard/customer_segments.parquet"
)

# =====================================================
# FILTER
# =====================================================

selected_segments = st.multiselect(
    "Pilih Segmen",
    sorted(df["customer_segment"].unique()),
    default=sorted(df["customer_segment"].unique())
)

filtered_df = df[
    df["customer_segment"].isin(selected_segments)
]

# =====================================================
# SUMMARY
# =====================================================

segment_summary = (
    filtered_df
    .groupby("customer_segment")
    .size()
    .reset_index(name="count")
)

segment_summary["percentage"] = (
    segment_summary["count"]
    /
    segment_summary["count"].sum()
    * 100
)

# =====================================================
# KPI
# =====================================================

st.subheader("Ringkasan Segmentasi")

col1, col2 = st.columns(2)

with col1:
    st.metric(
        "Total Pelanggan",
        f"{len(filtered_df):,}"
    )

with col2:
    st.metric(
        "Jumlah Segmen",
        segment_summary.shape[0]
    )

# =====================================================
# DISTRIBUTION BAR
# =====================================================

st.subheader("Distribusi Pelanggan per Segmen")

fig_bar = px.bar(
    segment_summary,
    x="customer_segment",
    y="count",
    text="count",
    color="customer_segment"
)

fig_bar.update_layout(
    showlegend=False,
    xaxis_title="Segmen",
    yaxis_title="Jumlah Pelanggan"
)

st.plotly_chart(
    fig_bar,
    use_container_width=True
)

# =====================================================
# PIE CHART
# =====================================================

st.subheader("Persentase Pelanggan per Segmen")

fig_pie = px.pie(
    segment_summary,
    names="customer_segment",
    values="count",
    hole=0.4
)

st.plotly_chart(
    fig_pie,
    use_container_width=True
)

# =====================================================
# TABLE
# =====================================================

st.subheader("Detail Segmentasi")

segment_summary = segment_summary.rename(
    columns={
        "customer_segment": "Segmen",
        "count": "Jumlah Pelanggan",
        "percentage": "Persentase (%)"
    }
)

segment_summary["Persentase (%)"] = (
    segment_summary["Persentase (%)"]
    .round(2)
)

st.dataframe(
    segment_summary,
    use_container_width=True
)

# =====================================================
# CUSTOMER SAMPLE
# =====================================================

st.subheader("Contoh Data Pelanggan")

st.dataframe(
    filtered_df[
        [
            "customer_id",
            "customer_segment",
            "total_revenue",
            "transaction_count",
            "recency_days",
            "churned"
        ]
    ].head(100),
    use_container_width=True
)