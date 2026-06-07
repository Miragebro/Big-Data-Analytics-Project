import streamlit as st
import pandas as pd
import plotly.express as px

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="Analisis Pendapatan",
    page_icon="",
    layout="wide"
)

# =====================================================
# LOAD DATA
# =====================================================

@st.cache_data
def load_data():
    return pd.read_parquet(
        "data/dashboard/monthly_revenue.parquet"
    )

revenue = load_data()

# =====================================================
# PREPARE DATA
# =====================================================

revenue["month"] = pd.to_datetime(revenue["month"])

monthly_total = (
    revenue.groupby("month")["revenue"]
    .sum()
    .reset_index()
    .sort_values("month")
)

category_revenue = (
    revenue.groupby("category")["revenue"]
    .sum()
    .reset_index()
    .sort_values("revenue", ascending=False)
)

# =====================================================
# KPI CALCULATIONS
# =====================================================

total_revenue = revenue["revenue"].sum()

avg_monthly_revenue = (
    monthly_total["revenue"].mean()
)

best_month_row = (
    monthly_total.loc[
        monthly_total["revenue"].idxmax()
    ]
)

best_month = best_month_row["month"]
best_month_revenue = best_month_row["revenue"]

best_category = (
    category_revenue.iloc[0]["category"]
)

first_month_revenue = (
    monthly_total.iloc[0]["revenue"]
)

last_month_revenue = (
    monthly_total.iloc[-1]["revenue"]
)

growth_rate = (
    (last_month_revenue - first_month_revenue)
    / first_month_revenue
    * 100
)

# =====================================================
# HEADER
# =====================================================

st.title("Analisis Pendapatan")

col1, col2, col3, col4, col5 = st.columns(
    [2,2,1.5,1.5,1]
)

with col1:
    st.metric(
        "Total Revenue",
        f"Rp {total_revenue:,.0f}"
    )

with col2:
    st.metric(
        "Rata-rata Revenue Bulanan",
        f"Rp {avg_monthly_revenue:,.0f}"
    )

with col3:
    st.metric(
        "Bulan Terbaik",
        best_month.strftime("%Y-%m"),
        f"Rp {best_month_revenue:,.0f}"
    )

with col4:
    st.metric(
        "Kategori Terbaik",
        best_category
    )

with col5:
    st.metric(
        "Growth Revenue",
        f"{growth_rate:.1f}%"
    )

st.divider()

# =====================================================
# TREND REVENUE
# =====================================================

st.subheader("Tren Pendapatan Bulanan")

fig = px.line(
    monthly_total,
    x="month",
    y="revenue",
    markers=True,
    title="Pendapatan Bulanan"
)

fig.update_layout(
    xaxis_title="Bulan",
    yaxis_title="Revenue",
    height=500
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# =====================================================
# PIE + CATEGORY BAR
# =====================================================

col1, col2 = st.columns(2)

with col1:

    st.subheader("Kontribusi Revenue per Kategori")

    fig = px.pie(
        category_revenue,
        names="category",
        values="revenue",
        hole=0.5
    )

    fig.update_layout(height=500)

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with col2:

    st.subheader("Revenue per Kategori")

    fig = px.bar(
        category_revenue,
        x="category",
        y="revenue",
        text="revenue"
    )

    fig.update_traces(
        texttemplate="%{text:,.0f}",
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Kategori",
        yaxis_title="Revenue",
        height=500
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# =====================================================
# CATEGORY TREND
# =====================================================

st.subheader("Revenue Bulanan per Kategori")

category_monthly = (
    revenue.groupby(
        ["month", "category"]
    )["revenue"]
    .sum()
    .reset_index()
)

fig = px.area(
    category_monthly,
    x="month",
    y="revenue",
    color="category",
    title="Revenue Bulanan Berdasarkan Kategori"
)

fig.update_layout(
    xaxis_title="Bulan",
    yaxis_title="Revenue",
    height=600
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()

# =====================================================
# TOP 10 MONTHS
# =====================================================

st.subheader("Top 10 Bulan dengan Pendapatan Tertinggi")

top_months = (
    monthly_total
    .sort_values(
        "revenue",
        ascending=False
    )
    .head(10)
)

fig = px.bar(
    top_months,
    x="month",
    y="revenue",
    text="revenue"
)

fig.update_traces(
    texttemplate="%{text:,.0f}",
    textposition="outside"
)

fig.update_layout(
    xaxis_title="Bulan",
    yaxis_title="Revenue",
    xaxis_tickformat="%Y-%m",
    height=500
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()

# =====================================================
# REVENUE SUMMARY
# =====================================================

st.subheader("Ringkasan Revenue per Kategori")

summary = (
    revenue.groupby("category")["revenue"]
    .agg(
        Total_Revenue="sum",
        Avg_Revenue="mean",
        Max_Revenue="max"
    )
    .reset_index()
)

display_summary = summary.copy()

display_summary["Total_Revenue"] = (
    display_summary["Total_Revenue"]
    .map(lambda x: f"Rp {x:,.0f}")
)

display_summary["Avg_Revenue"] = (
    display_summary["Avg_Revenue"]
    .map(lambda x: f"Rp {x:,.0f}")
)

display_summary["Max_Revenue"] = (
    display_summary["Max_Revenue"]
    .map(lambda x: f"Rp {x:,.0f}")
)

st.dataframe(
    display_summary,
    use_container_width=True
)

st.divider()

# =====================================================
# BUSINESS INSIGHTS
# =====================================================

largest_share = (
    category_revenue.iloc[0]["revenue"]
    / total_revenue
    * 100
)

st.subheader("Insight Bisnis")

st.success(
    f"""
1. Total revenue yang dihasilkan mencapai **Rp {total_revenue:,.0f}**.

2. Revenue tumbuh sekitar **{growth_rate:.1f}%**
   dibandingkan periode awal pengamatan.

3. Kategori dengan kontribusi terbesar adalah
   **{best_category}**
   dengan kontribusi sekitar
   **{largest_share:.1f}%**
   dari total revenue.

4. Bulan dengan performa terbaik adalah
   **{best_month.strftime('%Y-%m')}**
   dengan revenue sebesar
   **Rp {best_month_revenue:,.0f}**.

5. Revenue perusahaan menunjukkan tren yang
   relatif meningkat sepanjang periode analisis.

6. Kategori utama perusahaan masih menjadi
   penggerak terbesar pertumbuhan revenue.

7. Monitoring revenue bulanan membantu
   mengidentifikasi peak season dan low season.

8. Strategi promosi dan pengelolaan stok
   sebaiknya difokuskan pada kategori dengan
   kontribusi revenue terbesar.
"""
)