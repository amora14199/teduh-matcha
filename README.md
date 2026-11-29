# Teduh Matcha: Dashboard Manajemen Restoran

Proyek Akhir Visualisasi Data. Dashboard interaktif untuk restoran fiktif **Teduh Matcha**
(matcha cafe and dessert bar, 3 cabang di Padang) dengan tagline "Hijau yang menenangkan".

**Penulis:** Sasya Zamora (NIM 2411533014)

> Seluruh data pada proyek ini adalah **data sintetis** yang dibuat dengan kode (seed acak 42).
> Brand, cabang, dan angka-angkanya fiktif. Sebagian masalah kualitas data (nilai kosong, duplikat,
> format tidak konsisten, outlier) sengaja disisipkan untuk keperluan latihan pembersihan data.

## Fitur
- 7 halaman: Overview, Penjualan, Dapur, Meja, Inventaris, Food Cost & Profit, Analisis Pelanggan
- Filter global: rentang tanggal, cabang, tipe pesanan
- 6 KPI, insight otomatis berbasis aturan bisnis, peta cabang
- Visualisasi kualitatif (diagram alur, word cloud) dan kuantitatif (line, bar, heatmap, scatter, histogram, box plot)

## Struktur folder
```
data/raw/      data mentah (7 tabel CSV)
data/clean/    data bersih dan metrik turunan
src/           skrip pembuatan data, eksplorasi, pembersihan, validasi
app/           kode dashboard (Overview.py, utils.py, pages/)
reports/       screenshot dan dokumen laporan
requirements.txt
```

## Cara menjalankan
Persyaratan: Python 3.13, Windows.

```
py -3.13 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app/Overview.py
```

Dataset sudah tersedia di `data/`. Untuk membuat ulang dari awal:

```
python src/01_buat_data_master.py
python src/02_buat_data_transaksi.py
python src/04_pembersihan.py
```

## Teknologi
Python, pandas, numpy, Plotly, Matplotlib, Seaborn, Streamlit, wordcloud, Faker.