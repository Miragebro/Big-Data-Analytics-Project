import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(layout="wide")

st.title("Executive Summary")

# =====================================================
# LOAD DATA
# =====================================================

segment_df = pd.read_parquet(
    "data/dashboard/customer_segments.parquet"
)

churn_df = pd.read_parquet(
    "data/dashboard/churn_summary.parquet"
)

feature_df = pd.read_parquet(
    "data/dashboard/feature_importance.parquet"
)

revenue_df = pd.read_parquet(
    "data/dashboard/monthly_revenue.parquet"
)

# =====================================================
# KPI
# =====================================================

total_customers = len(segment_df)

churn_customers = int(
    segment_df["churned"].sum()
)

active_customers = (
    total_customers - churn_customers
)

churn_rate = (
    churn_customers / total_customers * 100
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Pelanggan",
    f"{total_customers:,}"
)

col2.metric(
    "Pelanggan Aktif",
    f"{active_customers:,}"
)

col3.metric(
    "Pelanggan Churn",
    f"{churn_customers:,}"
)

col4.metric(
    "Churn Rate",
    f"{churn_rate:.2f}%"
)

st.divider()

# =====================================================
# BUSINESS INSIGHTS
# =====================================================

largest_segment = (
    segment_df["customer_segment"]
    .value_counts()
    .idxmax()
)

largest_segment_pct = (
    segment_df["customer_segment"]
    .value_counts(normalize=True)
    .max() * 100
)

top_feature = (
    feature_df
    .sort_values("importance", ascending=False)
    .iloc[0]["feature"]
)

st.subheader("Temuan Utama")

st.success(
    f"""
    • Total pelanggan yang dianalisis: **{total_customers:,}**

    • Tingkat churn saat ini sebesar **{churn_rate:.2f}%**

    • Segmen terbesar adalah **{largest_segment}**
      dengan proporsi **{largest_segment_pct:.1f}%**

    • Faktor paling berpengaruh terhadap churn adalah
      **{top_feature}**

    • Data diproses menggunakan Apache Spark dan
      disimpan pada Hadoop HDFS.
    """
)

# =====================================================
# CHARTS
# =====================================================

left, right = st.columns(2)

# ----------------------------------
# Segment Distribution
# ----------------------------------

segment_count = (
    segment_df["customer_segment"]
    .value_counts()
    .reset_index()
)

segment_count.columns = [
    "Segment",
    "Jumlah"
]

fig_segment = px.pie(
    segment_count,
    values="Jumlah",
    names="Segment",
    hole=0.4,
    title="Distribusi Segmen Pelanggan"
)

left.plotly_chart(
    fig_segment,
    use_container_width=True
)

# ----------------------------------
# Feature Importance
# ----------------------------------

fig_feature = px.bar(
    feature_df.sort_values(
        "importance",
        ascending=True
    ),
    x="importance",
    y="feature",
    orientation="h",
    title="Feature Importance Random Forest"
)

right.plotly_chart(
    fig_feature,
    use_container_width=True
)

# =====================================================
# REVENUE TREND
# =====================================================

st.subheader("Tren Pendapatan")

monthly_total = (
    revenue_df.groupby("month")["revenue"]
    .sum()
    .reset_index()
)

monthly_total = monthly_total.sort_values(
    "month"
)

fig_revenue = px.line(
    monthly_total,
    x="month",
    y="revenue",
    markers=True,
    title="Tren Pendapatan Bulanan"
)

fig_revenue.update_layout(
    xaxis_title="Bulan",
    yaxis_title="Pendapatan"
)

st.plotly_chart(
    fig_revenue,
    use_container_width=True
)

# =====================================================
# TOP SEGMENTS TABLE
# =====================================================

st.subheader("Ringkasan Segmen")

summary = (
    segment_df["customer_segment"]
    .value_counts()
    .reset_index()
)

summary.columns = [
    "Segmen",
    "Jumlah Pelanggan"
]

summary["Persentase"] = (
    summary["Jumlah Pelanggan"]
    / summary["Jumlah Pelanggan"].sum()
    * 100
).round(2)

st.dataframe(
    summary,
    use_container_width=True
)