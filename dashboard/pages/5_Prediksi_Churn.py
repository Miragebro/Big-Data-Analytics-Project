import streamlit as st
import pandas as pd
import plotly.express as px
import joblib
import numpy as np

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="Prediksi Churn",
    page_icon="",
    layout="wide"
)

# =====================================================
# LOAD MODEL
# =====================================================

@st.cache_resource
def load_model():
    return joblib.load("models/churn_rf.pkl")

model = load_model()

# =====================================================
# LOAD DATA
# =====================================================

@st.cache_data
def load_customer_data():
    return pd.read_parquet(
        "data/dashboard/customer_segments.parquet"
    )

@st.cache_data
def load_feature_importance():
    return pd.read_parquet(
        "data/dashboard/feature_importance.parquet"
    )

customer_df = load_customer_data()
feature_df = load_feature_importance()

# =====================================================
# TITLE
# =====================================================

st.title("Prediksi Churn Pelanggan")

st.markdown("---")

# =====================================================
# MODEL INFORMATION
# =====================================================

st.header("Informasi Model")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Model",
        "Random Forest"
    )

with col2:
    st.metric(
        "Accuracy",
        "91.86%"
    )

with col3:
    st.metric(
        "F1 Score",
        "91.61%"
    )

with col4:
    st.metric(
        "ROC AUC",
        "95.64%"
    )

st.markdown("---")

# =====================================================
# FEATURE IMPORTANCE
# =====================================================

st.subheader("Feature Importance")

fig = px.bar(
    feature_df.sort_values(
        "importance",
        ascending=True
    ),
    x="importance",
    y="feature",
    orientation="h",
    text="importance"
)

fig.update_layout(
    height=450
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.markdown("---")

# =====================================================
# MANUAL PREDICTION
# =====================================================

st.header("Prediksi Manual")

col1, col2 = st.columns(2)

with col1:

    total_revenue = st.number_input(
        "Total Revenue",
        min_value=0.0,
        value=1000.0
    )

    avg_transaction_value = st.number_input(
        "Average Transaction Value",
        min_value=0.0,
        value=25.0
    )

    transaction_count = st.number_input(
        "Transaction Count",
        min_value=0,
        value=10
    )

with col2:

    total_quantity = st.number_input(
        "Total Quantity",
        min_value=0,
        value=20
    )

    customer_lifetime_days = st.number_input(
        "Customer Lifetime Days",
        min_value=0,
        value=365
    )

if st.button("Prediksi Churn"):

    X = pd.DataFrame(
        [[
            total_revenue,
            avg_transaction_value,
            transaction_count,
            total_quantity,
            customer_lifetime_days
        ]],
        columns=[
            "total_revenue",
            "avg_transaction_value",
            "transaction_count",
            "total_quantity",
            "customer_lifetime_days"
        ]
    )

    prediction = model.predict(X)[0]

    probability = model.predict_proba(X)[0][1]

    st.subheader("Hasil Prediksi")

    st.metric(
        "Probabilitas Churn",
        f"{probability*100:.2f}%"
    )

    st.progress(float(probability))

    if prediction == 1:

        st.error(
            f"Pelanggan diprediksi CHURN ({probability*100:.2f}%)"
        )

    else:

        st.success(
            f"Pelanggan diprediksi AKTIF ({(1-probability)*100:.2f}%)"
        )

st.markdown("---")

# =====================================================
# EXISTING CUSTOMER
# =====================================================

st.header("Prediksi Customer Existing")

customer_id = st.selectbox(
    "Pilih Customer",
    customer_df["customer_id"].unique()
)

selected_customer = customer_df[
    customer_df["customer_id"] == customer_id
].iloc[0]

st.dataframe(
    pd.DataFrame([selected_customer]),
    use_container_width=True
)

if st.button("Prediksi Customer Terpilih"):

    X = pd.DataFrame(
        [[
            selected_customer["total_revenue"],
            selected_customer["avg_transaction_value"],
            selected_customer["transaction_count"],
            selected_customer["total_quantity"],
            selected_customer["customer_lifetime_days"]
        ]],
        columns=[
            "total_revenue",
            "avg_transaction_value",
            "transaction_count",
            "total_quantity",
            "customer_lifetime_days"
        ]
    )

    prediction = model.predict(X)[0]

    probability = model.predict_proba(X)[0][1]

    st.subheader("Hasil Prediksi Customer")

    st.metric(
        "Probabilitas Churn",
        f"{probability*100:.2f}%"
    )

    st.progress(float(probability))

    if prediction == 1:

        st.error(
            f"Customer {customer_id} diprediksi CHURN"
        )

    else:

        st.success(
            f"Customer {customer_id} diprediksi AKTIF"
        )

st.markdown("---")

# =====================================================
# SEGMENT DISTRIBUTION
# =====================================================

st.header("Distribusi Segment Pelanggan")

segment_summary = (
    customer_df
    .groupby("customer_segment")
    .size()
    .reset_index(name="count")
)

fig_segment = px.pie(
    segment_summary,
    names="customer_segment",
    values="count",
    hole=0.4
)

st.plotly_chart(
    fig_segment,
    use_container_width=True
)

st.markdown("---")

# =====================================================
# MODEL INTERPRETATION
# =====================================================

st.header("Interpretasi Model")

st.info(
    """
    Model Random Forest digunakan untuk memprediksi kemungkinan
    pelanggan melakukan churn berdasarkan perilaku historis.

    Faktor utama yang digunakan:

    • Total Revenue

    • Average Transaction Value

    • Transaction Count

    • Total Quantity

    • Customer Lifetime Days

    Semakin rendah nilai Customer Lifetime Days dan
    aktivitas transaksi pelanggan, maka risiko churn
    cenderung meningkat.
    """
)

# =====================================================
# FEATURE TABLE
# =====================================================

st.subheader("Detail Importance Feature")

feature_df = feature_df.sort_values(
    "importance",
    ascending=False
)

feature_df["importance_pct"] = (
    feature_df["importance"] * 100
).round(2)

st.dataframe(
    feature_df,
    use_container_width=True
)