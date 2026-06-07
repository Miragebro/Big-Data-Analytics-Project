# Big Data Analytics Project

Repositori ini berisi pipeline analitik pelanggan end-to-end dan dashboard Streamlit untuk:

- Segmentasi pelanggan dengan logika RFM
- Analisis churn
- Analisis retensi
- Analisis tren pendapatan
- Prediksi churn dengan machine learning

Project ini menggabungkan DuckDB untuk filtering awal, PySpark untuk feature engineering dan agregasi, scikit-learn dan Spark ML untuk modeling, serta Streamlit untuk antarmuka dashboard.

## Struktur Repository

- `dashboard/` - aplikasi Streamlit dan halaman-halamannya
- `src/ingestion/` - skrip inspeksi data mentah dan filtering sales
- `src/feature_engineering/` - fitur pelanggan, segmentasi RFM, cohort retention
- `src/analytics/` - tabel ringkasan siap dashboard
- `src/ml/` - skrip training model churn
- `src/visualization/` - skrip pembuatan chart
- `hadoop-docker/` - stack Hadoop / Spark lokal opsional
- `data/raw/` - file CSV sumber
- `data/filtered/` - data sales yang sudah difilter
- `data/processed/` - tabel fitur antara
- `data/dashboard/` - file parquet siap dashboard
- `models/` - artefak model yang sudah disimpan
- `reports/figures/` - chart statis hasil generate

## Apa Yang Dilakukan Project Ini

Alur datanya adalah:

1. Memuat data sales mentah dari CSV.
2. Memfilter sales untuk dua tahun terakhir.
3. Membuat fitur level pelanggan dan segmentasi RFM.
4. Menghasilkan tabel dashboard untuk churn, retensi, pendapatan, dan feature importance.
5. Melatih model prediksi churn.
6. Menampilkan hasilnya di dashboard Streamlit.

## Prasyarat

Siapkan hal berikut sebelum menjalankan project:

- Python 3.10+ disarankan
- Runtime Java yang kompatibel dengan PySpark, idealnya JDK 8 atau JDK 11
- Docker Desktop jika ingin menjalankan stack container Hadoop / Spark

## Dependensi Python

Install paket yang tercantum di `requirements.txt`.

## Letak Data Mentah

Tempatkan file CSV sumber di `data/raw/full/` dengan nama file yang diharapkan oleh skrip:

- `data/raw/full/sales.csv`
- `data/raw/full/items.csv`
- `data/raw/full/customers.csv` jika Anda memiliki file master pelanggan

Pipeline saat ini membaca `sales.csv` dan `items.csv` secara langsung. File lain boleh tetap berada di folder raw data yang sama jika memang bagian dari dataset sumber.

## Setup yang Disarankan

### 1. Buat dan aktifkan virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependensi

```powershell
pip install -r requirements.txt
```

### 3. Letakkan data mentah

Salin file CSV sumber ke `data/raw/full/` sebelum menjalankan pipeline.

### 4. Buat dataset hasil filtering lokal

```powershell
python src/ingestion/filter_sales.py
```

Skrip ini membaca `data/raw/full/sales.csv` dan membuat:

- `data/filtered/sales_2years.csv`
- `data/filtered/sales_2years.parquet`
- `data/sample/sample_100k.parquet`

### 5. Bangun fitur pelanggan dan tabel dashboard

Jalankan skrip berikut secara berurutan:

```powershell
python src/feature_engineering/build_customer_features.py
python src/feature_engineering/build_rfm_segments.py
python src/feature_engineering/build_cohort_retention.py
python src/analytics/build_churn_summary.py
python src/analytics/build_feature_importance.py
python src/analytics/build_monthly_revenue.py
```

Skrip-skrip ini menghasilkan file parquet yang dipakai oleh dashboard.

### 6. Latih model churn

Untuk model scikit-learn lokal yang dipakai dashboard:

```powershell
python src/ml/train_sklearn_model.py
```

Ini akan menyimpan `models/churn_rf.pkl`.

Skrip training berbasis Spark di `src/ml/train_churn_model.py` membutuhkan setup HDFS dan ditujukan untuk workflow container Hadoop / Spark.

## Stack Hadoop / Spark Opsional

Jika ingin memakai workflow Spark berbasis container, jalankan stack dari `hadoop-docker/`:

```powershell
cd hadoop-docker
docker compose up -d
```

File compose akan menjalankan:

- HDFS NameNode di `localhost:9870`
- HDFS di `hdfs://namenode:9000`
- Container Spark untuk menjalankan job Spark

## Menjalankan Dashboard

Setelah file parquet dan artefak model selesai dibuat:

```powershell
streamlit run dashboard/Home.py
```

## File Output yang Dibutuhkan Dashboard

Aplikasi Streamlit membaca file berikut:

- `data/dashboard/customer_segments.parquet`
- `data/dashboard/churn_summary.parquet`
- `data/dashboard/feature_importance.parquet`
- `data/dashboard/monthly_revenue.parquet`
- `data/dashboard/cohort_retention.parquet`
- `models/churn_rf.pkl`

## Catatan Penting Path

Kode saat ini memiliki satu ketidaksesuaian path yang perlu diperhatikan:

- `src/feature_engineering/build_cohort_retention.py` writes `data/processed/cohort_retention.parquet`
- `dashboard/pages/3_Analisis_Retensi.py` reads `data/dashboard/cohort_retention.parquet`

Sebelum membuka dashboard, salin file yang dihasilkan ke `data/dashboard/` atau ubah path dashboard supaya kedua sisi mengarah ke file parquet yang sama.