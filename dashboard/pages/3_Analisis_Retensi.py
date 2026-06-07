import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(layout="wide")

# =====================================================
# LOAD DATA
# =====================================================

cohort = pd.read_parquet("data/dashboard/cohort_retention.parquet")

cohort["cohort_month"] = pd.to_datetime(cohort["cohort_month"])
cohort["purchase_month"] = pd.to_datetime(cohort["purchase_month"])

# =====================================================
# BUILD COHORT MATRIX
# =====================================================

cohort["month_number"] = (
    (cohort["purchase_month"].dt.year - cohort["cohort_month"].dt.year) * 12
    + (cohort["purchase_month"].dt.month - cohort["cohort_month"].dt.month)
)

retention_matrix = cohort.pivot_table(
    index="cohort_month",
    columns="month_number",
    values="active_customers",
    aggfunc="sum"
)

retention_matrix = retention_matrix.div(
    retention_matrix[0], axis=0
) * 100

# =====================================================
# KPIs
# =====================================================

total_cohorts = retention_matrix.shape[0]

month1_retention = (
    retention_matrix[1].dropna().mean()
    if 1 in retention_matrix.columns
    else 0
)

# Mature cohorts only (minimum 6 months history)
mature_cohorts = retention_matrix.dropna(thresh=6)

last_retention = mature_cohorts.ffill(axis=1).iloc[:, -1]

best_cohort = last_retention.idxmax()
best_retention = last_retention.max()

# =====================================================
# HEADER
# =====================================================

st.title("Analisis Retensi Pelanggan")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Jumlah Cohort", f"{total_cohorts}")

with col2:
    st.metric(
        "Cohort Terbaik",
        best_cohort.strftime("%Y-%m")
    )

with col3:
    st.metric(
        "Retensi Bulan 1",
        f"{month1_retention:.1f}%"
    )

with col4:
    st.metric(
        "Retensi Terbaik",
        f"{best_retention:.1f}%"
    )

st.divider()

# =====================================================
# HEATMAP
# =====================================================

st.subheader("Heatmap Retensi Cohort")

heatmap = px.imshow(
    retention_matrix.round(1),
    text_auto=".1f",
    color_continuous_scale="Blues",
    aspect="auto",
    labels=dict(
        x="Bulan Sejak Akuisisi",
        y="Cohort",
        color="Retensi (%)"
    )
)

heatmap.update_layout(
    height=650
)

st.plotly_chart(
    heatmap,
    use_container_width=True
)

st.divider()

# =====================================================
# AVERAGE RETENTION CURVE
# =====================================================

st.subheader("Kurva Retensi Rata-rata")

cohort_count = retention_matrix.count()

avg_retention = pd.DataFrame({
    "month_number": retention_matrix.columns,
    "retention_rate": retention_matrix.mean(),
    "cohort_count": cohort_count
})

# Only keep months with enough cohorts
avg_retention = avg_retention[
    avg_retention["cohort_count"] >= 5
]

fig_curve = px.line(
    avg_retention,
    x="month_number",
    y="retention_rate",
    markers=True,
    labels={
        "month_number": "Bulan Sejak Pembelian Pertama",
        "retention_rate": "Retensi (%)"
    }
)

fig_curve.update_layout(
    height=500
)

st.plotly_chart(
    fig_curve,
    use_container_width=True
)

st.divider()

# =====================================================
# TOP COHORTS
# =====================================================

st.subheader("Top 10 Cohort dengan Retensi Bulan-6 Terbaik")

if 6 in retention_matrix.columns:

    month6 = (
        retention_matrix[6]
        .dropna()
        .sort_values(ascending=False)
        .head(10)
    )

    top_df = pd.DataFrame({
        "Cohort": month6.index.strftime("%Y-%m"),
        "Retensi": month6.values
    })

    fig_top = px.bar(
        top_df,
        x="Cohort",
        y="Retensi",
        text="Retensi"
    )

    fig_top.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside"
    )

    fig_top.update_layout(
        height=500
    )

    st.plotly_chart(
        fig_top,
        use_container_width=True
    )

st.divider()

# =====================================================
# INDIVIDUAL COHORT
# =====================================================

st.subheader("Analisis Cohort Individual")

cohort_list = (
    retention_matrix.index
    .strftime("%Y-%m")
    .tolist()
)

selected = st.selectbox(
    "Pilih Cohort",
    cohort_list
)

selected_date = pd.to_datetime(selected)

curve = retention_matrix.loc[selected_date]

curve_df = pd.DataFrame({
    "Month": curve.index,
    "Retention": curve.values
}).dropna()

fig_single = px.line(
    curve_df,
    x="Month",
    y="Retention",
    markers=True,
    title=f"Retention Curve Cohort {selected}"
)

fig_single.update_layout(
    height=500
)

st.plotly_chart(
    fig_single,
    use_container_width=True
)

st.divider()

# =====================================================
# SUMMARY TABLE
# =====================================================

st.subheader("Ringkasan Retensi per Cohort")

summary = pd.DataFrame({
    "Cohort": retention_matrix.index.strftime("%Y-%m"),
    "Retensi Terakhir (%)":
        retention_matrix.ffill(axis=1).iloc[:, -1].round(2)
})

summary = summary.sort_values(
    "Retensi Terakhir (%)",
    ascending=False
)

st.dataframe(
    summary,
    use_container_width=True
)

st.divider()

# =====================================================
# BUSINESS INSIGHTS
# =====================================================

best_month6 = (
    retention_matrix[6]
    .dropna()
    .idxmax()
)

best_month6_value = (
    retention_matrix[6]
    .dropna()
    .max()
)

st.subheader("💡 Insight Bisnis")

st.success(
    f"""
1. Terdapat **{total_cohorts} cohort** pelanggan yang dianalisis.

2. Retensi rata-rata bulan pertama mencapai **{month1_retention:.1f}%**.

3. Cohort terbaik berdasarkan **retensi bulan ke-6** adalah
   **{best_month6.strftime('%Y-%m')}**
   dengan retensi sekitar **{best_month6_value:.1f}%**.

4. Mayoritas penurunan pelanggan terjadi pada
   **1–3 bulan pertama setelah akuisisi**.

5. Pelanggan yang berhasil melewati fase awal
   cenderung memiliki loyalitas jangka panjang lebih tinggi.

6. Fokus program retensi sebaiknya dilakukan pada
   **30–90 hari pertama setelah pembelian pertama**.
"""
)