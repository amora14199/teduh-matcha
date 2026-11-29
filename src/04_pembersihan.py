from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
CLEAN = BASE / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

orders = pd.read_csv(RAW / "orders.csv")
items = pd.read_csv(RAW / "order_items.csv")
menu = pd.read_csv(RAW / "menu_cost.csv")
inventory = pd.read_csv(RAW / "inventory.csv")
feedback = pd.read_csv(RAW / "feedback.csv")
branches = pd.read_csv(RAW / "branches.csv")
tables = pd.read_csv(RAW / "tables.csv")

TIPE_VALID = ["Dine-in", "Takeaway", "Delivery"]
METODE_VALID = ["QRIS", "Tunai", "Debit", "E-Wallet"]
MAP_TIPE = {"dinein": "Dine-in", "takeaway": "Takeaway", "delivery": "Delivery"}
MAP_METODE = {"qris": "QRIS", "tunai": "Tunai", "debit": "Debit", "e-wallet": "E-Wallet"}

# ================= HITUNG MASALAH (SEBELUM) =================
s_kosong = int(orders["metode_bayar"].isna().sum())
s_dup = int(orders.duplicated().sum())
s_metode = int((orders["metode_bayar"].notna() & ~orders["metode_bayar"].isin(METODE_VALID)).sum())
s_tipe = int((~orders["tipe_pesanan"].isin(TIPE_VALID)).sum())
s_harga = int(pd.to_numeric(items["harga_satuan"], errors="coerce").isna().sum())
s_out_t = int((items["waktu_persiapan_menit"] > 120).sum())
s_out_q = int((items["qty"] >= 10).sum())
baris_orders_awal = len(orders)

# ================= PEMBERSIHAN ORDERS =================
# 1) format metode_bayar
orders["metode_bayar"] = orders["metode_bayar"].str.strip().str.lower().map(MAP_METODE)
# 2) nilai kosong metode_bayar -> label "Tidak diketahui"
orders["metode_bayar"] = orders["metode_bayar"].fillna("Tidak diketahui")
# 3) format tipe_pesanan
kunci = orders["tipe_pesanan"].str.strip().str.lower().str.replace(r"[\s\-]", "", regex=True)
orders["tipe_pesanan"] = kunci.map(MAP_TIPE)
assert orders["tipe_pesanan"].notna().all(), "Ada tipe_pesanan yang tidak dikenali"
# 4) duplikat
orders = orders.drop_duplicates().reset_index(drop=True)

# ================= PEMBERSIHAN ORDER_ITEMS =================
# 5) tipe data harga_satuan: "Rp28.000" -> 28000
items["harga_satuan"] = items["harga_satuan"].astype(str).str.replace(r"\D", "", regex=True).astype(int)
# 6) outlier: ganti dengan median menu yang sama (dihitung dari data wajar)
m_t = items["waktu_persiapan_menit"] > 120
m_q = items["qty"] >= 10
normal = items[~m_t & ~m_q]
med_waktu = normal.groupby("menu_id")["waktu_persiapan_menit"].median()
med_qty = normal.groupby("menu_id")["qty"].median()
items.loc[m_t, "waktu_persiapan_menit"] = items.loc[m_t, "menu_id"].map(med_waktu)
items.loc[m_q, "qty"] = items.loc[m_q, "menu_id"].map(med_qty).round().astype(int)

# ================= LOG PEMBERSIHAN =================
sesudah_harga = int(pd.to_numeric(items["harga_satuan"], errors="coerce").isna().sum())
log = pd.DataFrame([
    ["Nilai kosong (metode_bayar)", s_kosong, "Isi label 'Tidak diketahui'",
     "Kategori tidak bisa dirata-ratakan; jumlah transaksi tetap utuh", int(orders["metode_bayar"].isna().sum())],
    ["Data duplikat (orders)", s_dup, "drop_duplicates()",
     "Satu pesanan tidak boleh dihitung dua kali", int(orders.duplicated().sum())],
    ["Tipe data salah (harga_satuan teks 'Rp28.000')", s_harga, "Hapus non-angka lalu ubah ke integer",
     "Harga harus numerik agar bisa dihitung", sesudah_harga],
    ["Outlier waktu_persiapan (>120 menit)", s_out_t, "Ganti dengan median menu yang sama",
     "Tidak masuk akal untuk menu cafe; baris dipertahankan agar omzet utuh", int((items["waktu_persiapan_menit"] > 120).sum())],
    ["Outlier qty (>=10)", s_out_q, "Ganti dengan median menu yang sama",
     "Qty normal 1 sampai 3; nilai 30 dianggap salah input", int((items["qty"] >= 10).sum())],
    ["Format tidak konsisten (metode_bayar)", s_metode, "strip, lowercase, lalu mapping ke format standar",
     "Agar 'qris' dan 'QRIS' tidak terhitung kategori berbeda", int((~orders["metode_bayar"].isin(METODE_VALID + ["Tidak diketahui"])).sum())],
    ["Format tidak konsisten (tipe_pesanan)", s_tipe, "strip, lowercase, hapus spasi dan strip, lalu mapping",
     "Agar 'Dine In' dan 'dine-in' menjadi satu kategori", int((~orders["tipe_pesanan"].isin(TIPE_VALID)).sum())],
], columns=["Masalah", "Jumlah ditemukan", "Teknik penanganan", "Alasan", "Jumlah setelah"])

# ================= METRIK TURUNAN =================
# Margin menu
menu["margin_rp"] = menu["harga_jual"] - menu["food_cost"]
menu["margin_pct"] = (menu["margin_rp"] / menu["harga_jual"] * 100).round(1)

# Metrik per item
items = items.merge(menu[["menu_id", "nama_menu", "kategori", "food_cost", "waktu_standar_menit"]], on="menu_id", how="left")
items["subtotal"] = items["qty"] * items["harga_satuan"]
items["profit"] = items["qty"] * (items["harga_satuan"] - items["food_cost"])
items["batas_waktu_menit"] = items["waktu_standar_menit"] * 1.5
items["terlambat"] = items["waktu_persiapan_menit"] > items["batas_waktu_menit"]

# Metrik per pesanan
agg = items.groupby("order_id").agg(
    total_order=("subtotal", "sum"),
    profit_order=("profit", "sum"),
    jumlah_item=("qty", "sum"),
    ada_terlambat=("terlambat", "max"),
).reset_index()
orders = orders.merge(agg, on="order_id", how="left")

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
waktu = pd.to_datetime(orders["waktu_order"])
orders["tanggal"] = waktu.dt.strftime("%Y-%m-%d")
orders["jam"] = waktu.dt.hour
orders["hari"] = waktu.dt.weekday.map(lambda i: HARI[i])
orders["akhir_pekan"] = waktu.dt.weekday >= 5
orders["jam_puncak"] = orders["jam"].isin([12, 13, 18, 19])

# Okupansi meja per cabang, tanggal, jam (pendekatan: meja yang punya pesanan dine-in pada jam itu)
dine = orders[orders["tipe_pesanan"] == "Dine-in"]
terpakai = dine.groupby(["branch_id", "tanggal", "jam"])["table_id"].nunique().reset_index(name="meja_terpakai")
grid = pd.MultiIndex.from_product(
    [branches["branch_id"], sorted(orders["tanggal"].unique()), range(9, 21)],
    names=["branch_id", "tanggal", "jam"]).to_frame(index=False)
okupansi = grid.merge(terpakai, on=["branch_id", "tanggal", "jam"], how="left")
okupansi["meja_terpakai"] = okupansi["meja_terpakai"].fillna(0).astype(int)
total_meja = tables.groupby("branch_id").size().rename("total_meja").reset_index()
okupansi = okupansi.merge(total_meja, on="branch_id")
okupansi["okupansi_pct"] = (okupansi["meja_terpakai"] / okupansi["total_meja"] * 100).round(1)

# Status stok
inventory["nilai_stok"] = (inventory["stok_saat_ini"] * inventory["harga_per_satuan"]).round(0)
inventory["status_stok"] = np.where(
    inventory["stok_saat_ini"] < inventory["stok_minimum"], "Kritis",
    np.where(inventory["stok_saat_ini"] < inventory["stok_minimum"] * 1.25, "Waspada", "Aman"))

# ================= SIMPAN =================
orders.to_csv(CLEAN / "orders_clean.csv", index=False)
items.to_csv(CLEAN / "order_items_clean.csv", index=False)
menu.to_csv(CLEAN / "menu_cost_clean.csv", index=False)
inventory.to_csv(CLEAN / "inventory_clean.csv", index=False)
okupansi.to_csv(CLEAN / "okupansi_per_jam.csv", index=False)
feedback.to_csv(CLEAN / "feedback_clean.csv", index=False)
branches.to_csv(CLEAN / "branches_clean.csv", index=False)
tables.to_csv(CLEAN / "tables_clean.csv", index=False)
log.to_csv(CLEAN / "log_pembersihan.csv", index=False)

# ================= RINGKASAN =================
pd.set_option("display.width", 220)
pd.set_option("display.max_colwidth", 60)
print("=== LOG PEMBERSIHAN ===")
print(log.to_string(index=False))
print("\nBaris orders  :", baris_orders_awal, "->", len(orders))
print("Baris items   :", len(items))
print("Total omzet   : Rp{:,}".format(int(orders["total_order"].sum())).replace(",", "."))
print("Pesanan terlambat: {} dari {} ({:.1f}%)".format(
    int(orders["ada_terlambat"].sum()), len(orders), orders["ada_terlambat"].mean() * 100))
print("\n=== MARGIN MENU (tertinggi ke terendah) ===")
print(menu.sort_values("margin_pct", ascending=False)[["menu_id", "nama_menu", "harga_jual", "food_cost", "margin_pct"]].to_string(index=False))
print("\n=== STATUS STOK ===")
print(inventory["status_stok"].value_counts())