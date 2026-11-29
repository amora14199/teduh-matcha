from pathlib import Path
import pandas as pd

CLEAN = Path(__file__).resolve().parent.parent / "data" / "clean"
orders = pd.read_csv(CLEAN / "orders_clean.csv")
items = pd.read_csv(CLEAN / "order_items_clean.csv")
menu = pd.read_csv(CLEAN / "menu_cost_clean.csv")
fb = pd.read_csv(CLEAN / "feedback_clean.csv")

food_cost = dict(zip(menu["menu_id"], menu["food_cost"]))
standar = dict(zip(menu["menu_id"], menu["waktu_standar_menit"]))


def hitung(judul, syarat):
    ids = {r.order_id for r in orders.itertuples() if syarat(r.branch_id, r.tanggal)}
    omzet, profit, telat = 0, 0, set()
    for r in items.itertuples():
        if r.order_id not in ids:
            continue
        omzet += r.qty * r.harga_satuan
        profit += r.qty * (r.harga_satuan - food_cost[r.menu_id])
        if r.waktu_persiapan_menit > 1.5 * standar[r.menu_id]:
            telat.add(r.order_id)
    rating = [r.rating for r in fb.itertuples() if r.order_id in ids]
    print(f"\n=== {judul} ===")
    print("Jumlah pesanan         :", len(ids))
    print("Total omzet            :", omzet)
    print("Rata-rata nilai pesanan:", round(omzet / len(ids)))
    print("Margin kotor (%)       :", round(profit / omzet * 100, 1))
    print("Pesanan terlambat (%)  :", round(len(telat) / len(ids) * 100, 1))
    print("Rating rata-rata       :", round(sum(rating) / len(rating), 2))


hitung("SEMUA DATA (filter penuh)", lambda b, t: True)
hitung("Pantai Padang, 22 sampai 28 Nov 2026",
       lambda b, t: b == "B03" and "2026-11-22" <= t <= "2026-11-28")