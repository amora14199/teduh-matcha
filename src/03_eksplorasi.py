from pathlib import Path
import pandas as pd

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)

orders = pd.read_csv(RAW / "orders.csv")
items = pd.read_csv(RAW / "order_items.csv")
feedback = pd.read_csv(RAW / "feedback.csv")

print("=== INFO ORDERS ===")
orders.info()
print("\n=== DESCRIBE ORDERS ===")
print(orders.describe())

print("\n=== INFO ORDER_ITEMS ===")
items.info()
print("\n=== DESCRIBE ORDER_ITEMS ===")
print(items.describe())

print("\n=== DISTRIBUSI ===")
print(orders["tipe_pesanan"].value_counts(dropna=False))
print(orders["metode_bayar"].value_counts(dropna=False))
print(feedback["rating"].value_counts().sort_index())

print("\n=== DETEKSI MASALAH KUALITAS DATA ===")
tipe_valid = ["Dine-in", "Takeaway", "Delivery"]
metode_valid = ["QRIS", "Tunai", "Debit", "E-Wallet"]

print("metode_bayar kosong              :", orders["metode_bayar"].isna().sum())
print("metode_bayar tidak sesuai format :", (~orders["metode_bayar"].dropna().isin(metode_valid)).sum())
print("tipe_pesanan tidak konsisten     :", (~orders["tipe_pesanan"].isin(tipe_valid)).sum())
print("baris order duplikat             :", orders.duplicated().sum())

harga_num = pd.to_numeric(items["harga_satuan"], errors="coerce")
print("harga_satuan bertipe teks        :", harga_num.isna().sum())
print("outlier waktu_persiapan (>120)   :", (items["waktu_persiapan_menit"] > 120).sum())
print("outlier qty (>=10)               :", (items["qty"] >= 10).sum())

print("\n=== CEK RELASI ANTAR TABEL ===")
print("Semua order_id di order_items ada di orders :", items["order_id"].isin(orders["order_id"]).all())
print("Semua order_id di feedback ada di orders    :", feedback["order_id"].isin(orders["order_id"]).all())