import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Dashboard Analitik Pelanggan",
    page_icon="",
    layout="wide"
)

# =====================================================
# LOAD DATA
# =====================================================

customer_df = pd.read_parquet(
    "data/dashboard/customer_segments.parquet"
)

# =====================================================
# KPI
# =====================================================

total_customers = len(customer_df)

active_customers = (
    customer_df["churned"] == 0
).sum()

churn_customers = (
    customer_df["churned"] == 1
).sum()

churn_rate = (
    churn_customers
    / total_customers
    * 100
)

# =====================================================
# HEADER
# =====================================================

st.title("Dashboard Analitik Pelanggan")

st.markdown("---")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Pelanggan",
        f"{total_customers:,}"
    )

with col2:
    st.metric(
        "Pelanggan Aktif",
        f"{active_customers:,}"
    )

with col3:
    st.metric(
        "Pelanggan Churn",
        f"{churn_customers:,}"
    )

with col4:
    st.metric(
        "Tingkat Churn",
        f"{churn_rate:.2f}%"
    )

st.markdown("---")

st.header("Ringkasan Dashboard")

st.markdown("""
Dashboard ini menyajikan:

- Segmentasi Pelanggan (RFM)
- Analisis Churn
- Analisis Retensi Pelanggan
- Analisis Pendapatan
- Hasil Machine Learning Random Forest

Dataset diproses menggunakan Apache Spark dan disimpan pada Hadoop HDFS.
""")