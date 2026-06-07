import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(layout="wide")

st.title("Analisis Churn Pelanggan")

# ==========================================================
# LOAD DATA
# ==========================================================

customer_df = pd.read_parquet(
    "data/dashboard/customer_segments.parquet"
)

churn_df = pd.read_parquet(
    "data/dashboard/churn_summary.parquet"
)

feature_df = pd.read_parquet(
    "data/dashboard/feature_importance.parquet"
)

# ==========================================================
# KPI
# ==========================================================

total_customer = len(customer_df)

active_customer = (
    customer_df["churned"] == 0
).sum()

churn_customer = (
    customer_df["churned"] == 1
).sum()

churn_rate = (
    churn_customer / total_customer * 100
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Pelanggan",
    f"{total_customer:,}"
)

col2.metric(
    "Pelanggan Aktif",
    f"{active_customer:,}"
)

col3.metric(
    "Pelanggan Churn",
    f"{churn_customer:,}"
)

col4.metric(
    "Tingkat Churn",
    f"{churn_rate:.2f}%"
)

st.divider()

# ==========================================================
# CHURN DISTRIBUTION
# ==========================================================

col1, col2 = st.columns(2)

with col1:

    st.subheader(
        "Distribusi Status Pelanggan"
    )

    fig = px.pie(
        churn_df,
        values="count",
        names="status",
        hole=0.45
    )

    fig.update_traces(
        textinfo="percent+label"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# ==========================================================
# CHURN DISTRIBUTION BY SEGMENT
# ==========================================================

with col2:

    segment_counts = (
        customer_df["customer_segment"]
        .value_counts()
        .reset_index()
    )

    segment_counts.columns = [
        "Segmen",
        "Jumlah"
    ]

    fig = px.bar(
        segment_counts,
        x="Segmen",
        y="Jumlah",
        text="Jumlah",
        color="Segmen"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# ==========================================================
# FEATURE IMPORTANCE
# ==========================================================

st.subheader(
    "Faktor yang Mempengaruhi Churn"
)

feature_df = feature_df.sort_values(
    "importance",
    ascending=True
)

fig = px.bar(
    feature_df,
    x="importance",
    y="feature",
    orientation="h",
    text="importance"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.info("""
### Interpretasi Model Random Forest

• Customer Lifetime merupakan faktor paling berpengaruh terhadap churn.

• Pelanggan dengan hubungan yang lebih singkat
cenderung memiliki risiko churn lebih tinggi.

• Avg Transaction Value dan Total Revenue
juga menjadi indikator penting.

• Semakin rendah aktivitas pelanggan,
semakin besar kemungkinan churn.
""")

st.divider()

# ==========================================================
# CUSTOMER PROFILE
# ==========================================================

st.subheader(
    "Profil Pelanggan Aktif vs Churn"
)

profile = (
    customer_df
    .groupby("churned")
    .agg(
        Avg_Revenue=("total_revenue", "mean"),
        Avg_Transaction=("transaction_count", "mean"),
        Avg_Quantity=("total_quantity", "mean"),
        Avg_Recency=("recency_days", "mean"),
        Avg_Lifetime=("customer_lifetime_days", "mean")
    )
)

profile.index = [
    "Aktif",
    "Churn"
]

st.dataframe(
    profile.round(2),
    use_container_width=True
)

fig.update_layout(
    xaxis_title="Metrik",
    yaxis_title="Nilai Rata-rata"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()

# ==========================================================
# SEGMENT RISK
# ==========================================================

st.subheader(
    "Ringkasan Risiko per Segmen"
)

segment_risk = (
    customer_df
    .groupby("customer_segment")
    .agg(
        Total_Pelanggan=("customer_id", "count"),
        Jumlah_Churn=("churned", "sum")
    )
    .reset_index()
)

segment_risk["Tingkat_Churn (%)"] = (
    segment_risk["Jumlah_Churn"]
    /
    segment_risk["Total_Pelanggan"]
    * 100
)

segment_risk = (
    segment_risk
    .sort_values(
        "Tingkat_Churn (%)",
        ascending=False
    )
)

st.dataframe(
    segment_risk.round(2),
    use_container_width=True
)

highest_risk = (
    segment_risk.iloc[0]
)

st.warning(
    f"""
Segmen dengan risiko churn tertinggi adalah
**{highest_risk['customer_segment']}**
dengan tingkat churn
**{highest_risk['Tingkat_Churn (%)']:.2f}%**
"""
)

st.divider()

# ==========================================================
# BUSINESS INSIGHT
# ==========================================================

st.subheader(
    "Insight Bisnis"
)

top_feature = (
    feature_df
    .sort_values(
        "importance",
        ascending=False
    )
    .iloc[0]["feature"]
)

st.success(f"""
1. Tingkat churn pelanggan saat ini adalah
**{churn_rate:.2f}%**.

2. Segmen dengan risiko churn tertinggi adalah
**{highest_risk['customer_segment']}**.

3. Faktor paling berpengaruh terhadap churn adalah
**{top_feature}** berdasarkan model Random Forest.

4. Pelanggan churn memiliki revenue,
jumlah transaksi, dan lifetime yang jauh lebih rendah
dibanding pelanggan aktif.

5. Fokus retensi sebaiknya diarahkan pada pelanggan
dengan recency tinggi dan customer lifetime rendah.
""")