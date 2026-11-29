from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"

tables = pd.read_csv(RAW / "tables.csv")
menu = pd.read_csv(RAW / "menu_cost.csv")

# ---------- ATURAN DISTRIBUSI ----------
TANGGAL = pd.date_range("2026-11-15", "2026-11-28")
JAM = list(range(9, 21))
BOBOT_JAM = np.array([0.03, 0.05, 0.08, 0.14, 0.12, 0.07, 0.08, 0.09, 0.08, 0.12, 0.10, 0.04])
BOBOT_JAM = BOBOT_JAM / BOBOT_JAM.sum()
JAM_PUNCAK = {12, 13, 18, 19}

# rata-rata pesanan per hari: (hari kerja, akhir pekan)
RATA = {"B01": (38, 30), "B02": (30, 38), "B03": (24, 50)}

BOBOT_MENU = np.array([0.14, 0.14, 0.10, 0.06, 0.03, 0.05, 0.04, 0.04, 0.06,
                       0.04, 0.06, 0.05, 0.04, 0.05, 0.04, 0.03, 0.03])
BOBOT_MENU = BOBOT_MENU / BOBOT_MENU.sum()

MENU_IDS = menu["menu_id"].to_numpy()
HARGA = dict(zip(menu["menu_id"], menu["harga_jual"]))
STATION = dict(zip(menu["menu_id"], menu["station"]))
WAKTU_STD = dict(zip(menu["menu_id"], menu["waktu_standar_menit"]))

TAMBAHAN_PUNCAK = {"Dapur Dessert": 0.55, "Dapur Ringan": 0.25, "Bar Matcha": 0.10}

KOMENTAR = {
    5: ["Matcha-nya pas", "Tempatnya nyaman", "Pelayanan cepat", "Pasti balik lagi"],
    4: ["Matcha-nya pas", "Tempatnya nyaman", "Pelayanan cepat", "Pasti balik lagi"],
    3: ["Lumayan", "Biasa saja"],
    2: ["Pesanan lama datang", "Kurang sesuai ekspektasi"],
    1: ["Pesanan lama datang", "Kurang sesuai ekspektasi"],
}

# ---------- BUAT PESANAN ----------
orders = []
for tgl in TANGGAL:
    akhir_pekan = tgl.weekday() >= 5
    for b, (rata_kerja, rata_wk) in RATA.items():
        n_order = rng.poisson(rata_wk if akhir_pekan else rata_kerja)
        meja_cabang = tables[tables["branch_id"] == b]
        for _ in range(n_order):
            jam = int(rng.choice(JAM, p=BOBOT_JAM))
            menit = int(rng.integers(0, 60))
            waktu = tgl + pd.Timedelta(hours=jam, minutes=menit)
            tipe = str(rng.choice(["Dine-in", "Takeaway", "Delivery"], p=[0.55, 0.30, 0.15]))

            if tipe == "Dine-in":
                meja = meja_cabang.iloc[int(rng.integers(0, len(meja_cabang)))]
                table_id = meja["table_id"]
                tamu = int(min(rng.choice([1, 2, 3, 4, 5, 6], p=[0.25, 0.35, 0.15, 0.15, 0.05, 0.05]),
                               meja["kapasitas"]))
            else:
                table_id, tamu = None, np.nan

            metode = str(rng.choice(["QRIS", "Tunai", "Debit", "E-Wallet"], p=[0.45, 0.15, 0.15, 0.25]))

            n_item = int(rng.choice([1, 2, 3, 4, 5], p=[0.25, 0.35, 0.22, 0.12, 0.06]))
            pilih = rng.choice(MENU_IDS, size=n_item, replace=False, p=BOBOT_MENU)

            items = []
            for m in pilih:
                qty = int(rng.choice([1, 2, 3], p=[0.8, 0.15, 0.05]))
                faktor = rng.normal(1.0, 0.18)
                if jam in JAM_PUNCAK:
                    faktor += TAMBAHAN_PUNCAK[STATION[m]]
                persiapan = round(max(1.0, WAKTU_STD[m] * faktor), 1)
                items.append((m, qty, HARGA[m], STATION[m], persiapan))

            orders.append({"branch_id": b, "table_id": table_id, "tipe": tipe,
                           "waktu_order": waktu, "tamu": tamu, "metode": metode, "items": items})

orders.sort(key=lambda o: o["waktu_order"])

# ---------- SUSUN TABEL ----------
order_rows, item_rows, fb_rows = [], [], []
for i, o in enumerate(orders, start=1):
    oid = f"ORD{i:05d}"
    order_rows.append({
        "order_id": oid, "branch_id": o["branch_id"], "table_id": o["table_id"],
        "tipe_pesanan": o["tipe"], "waktu_order": o["waktu_order"],
        "jumlah_tamu": o["tamu"], "metode_bayar": o["metode"],
    })
    rasio_telat = 0
    for m, qty, harga, station, persiapan in o["items"]:
        item_rows.append({
            "order_id": oid, "menu_id": m, "qty": qty, "harga_satuan": harga,
            "station": station, "waktu_persiapan_menit": persiapan,
        })
        rasio_telat = max(rasio_telat, persiapan / WAKTU_STD[m])

    if rng.random() < 0.35:  # tidak semua pelanggan memberi ulasan
        rating = int(rng.choice([5, 4, 3, 2, 1], p=[0.45, 0.33, 0.14, 0.05, 0.03]))
        if rasio_telat > 1.5 and rng.random() < 0.5:
            rating = max(1, rating - 1)
        komentar = str(rng.choice(KOMENTAR[rating])) if rng.random() < 0.75 else None
        fb_rows.append({"feedback_id": f"FB{len(fb_rows) + 1:05d}", "order_id": oid,
                        "rating": rating, "komentar": komentar})

orders_df = pd.DataFrame(order_rows)
orders_df["waktu_order"] = orders_df["waktu_order"].dt.strftime("%Y-%m-%d %H:%M:%S")
items_df = pd.DataFrame(item_rows)
feedback_df = pd.DataFrame(fb_rows)

# ---------- SUNTIK MASALAH KUALITAS DATA (DISENGAJA) ----------
# Supaya ada yang dibersihkan di Tahap 4, seperti data nyata yang tidak rapi.
N_KOSONG, N_CASE, N_TIPE, N_DUP = 25, 40, 60, 12
N_TEKS, N_OUT_T, N_OUT_Q = 20, 8, 3

# a) nilai kosong
idx = rng.choice(orders_df.index, size=N_KOSONG, replace=False)
orders_df.loc[idx, "metode_bayar"] = np.nan

# b) format tidak konsisten: metode_bayar jadi huruf kecil
pool = orders_df.index[orders_df["metode_bayar"].notna()]
idx = rng.choice(pool, size=N_CASE, replace=False)
orders_df.loc[idx, "metode_bayar"] = orders_df.loc[idx, "metode_bayar"].str.lower()

# c) format tidak konsisten: tipe_pesanan
VARIAN = {"Dine-in": ["dine-in", "Dine In", "DINE-IN"],
          "Takeaway": ["takeaway", "Take Away"],
          "Delivery": ["delivery ", " DELIVERY"]}
idx = rng.choice(orders_df.index, size=N_TIPE, replace=False)
for i in idx:
    orders_df.at[i, "tipe_pesanan"] = str(rng.choice(VARIAN[orders_df.at[i, "tipe_pesanan"]]))

# d) tipe data salah: harga_satuan menjadi teks "Rp28.000"
idx_teks = rng.choice(items_df.index, size=N_TEKS, replace=False)
items_df["harga_satuan"] = items_df["harga_satuan"].astype(object)
items_df.loc[idx_teks, "harga_satuan"] = items_df.loc[idx_teks, "harga_satuan"].apply(
    lambda x: f"Rp{int(x):,}".replace(",", "."))

# e) outlier tidak wajar
sisa = items_df.index.difference(idx_teks)
idx_t = rng.choice(sisa, size=N_OUT_T, replace=False)
items_df.loc[idx_t, "waktu_persiapan_menit"] = rng.integers(150, 300, size=N_OUT_T)
idx_q = rng.choice(sisa.difference(idx_t), size=N_OUT_Q, replace=False)
items_df.loc[idx_q, "qty"] = 30

# f) data duplikat pada orders
dup = orders_df.sample(N_DUP, random_state=SEED)
orders_df = pd.concat([orders_df, dup], ignore_index=True)

# ---------- SIMPAN ----------
orders_df.to_csv(RAW / "orders.csv", index=False)
items_df.to_csv(RAW / "order_items.csv", index=False)
feedback_df.to_csv(RAW / "feedback.csv", index=False)

print("orders     :", len(orders_df), "baris")
print("order_items:", len(items_df), "baris")
print("feedback   :", len(feedback_df), "baris")
print("Rentang    :", orders_df["waktu_order"].min(), "s/d", orders_df["waktu_order"].max())
print("--- Masalah yang disuntikkan (kunci jawaban untuk Tahap 4) ---")
print("metode_bayar kosong          :", N_KOSONG)
print("metode_bayar huruf kecil     :", N_CASE)
print("tipe_pesanan tidak konsisten :", N_TIPE)
print("baris order duplikat         :", N_DUP)
print("harga_satuan bertipe teks    :", N_TEKS)
print("outlier waktu_persiapan      :", N_OUT_T)
print("outlier qty (30)             :", N_OUT_Q)