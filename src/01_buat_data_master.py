from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

# 1. BRANCHES (koordinat perkiraan, cabang bersifat fiktif)
branches = pd.DataFrame([
    {"branch_id": "B01", "nama": "Teduh Matcha Limau Manis",    "kota": "Padang", "latitude": -0.9144, "longitude": 100.4573},
    {"branch_id": "B02", "nama": "Teduh Matcha Khatib Sulaiman", "kota": "Padang", "latitude": -0.9051, "longitude": 100.3630},
    {"branch_id": "B03", "nama": "Teduh Matcha Pantai Padang",   "kota": "Padang", "latitude": -0.9490, "longitude": 100.3560},
])

# 2. TABLES (meja)
jumlah_meja = {"B01": 20, "B02": 16, "B03": 24}
rows = []
for b, n in jumlah_meja.items():
    for i in range(1, n + 1):
        rows.append({
            "table_id": f"{b}-T{i:02d}",
            "branch_id": b,
            "kapasitas": int(rng.choice([2, 4, 6], p=[0.4, 0.45, 0.15])),
            "area": "Outdoor" if i > int(n * 0.7) else "Indoor",
        })
tables = pd.DataFrame(rows)

# 3. MENU_COST
menu_data = [
    # menu_id, nama_menu, kategori, harga_jual, food_cost, station, waktu_standar_menit
    ("M01", "Matcha Latte",            "Minuman", 28000, 11000, "Bar Matcha",    4),
    ("M02", "Iced Matcha Latte",       "Minuman", 29000, 11500, "Bar Matcha",    4),
    ("M03", "Strawberry Matcha",       "Minuman", 34000, 15000, "Bar Matcha",    5),
    ("M04", "Coconut Matcha",          "Minuman", 32000, 13000, "Bar Matcha",    5),
    ("M05", "Ceremonial Matcha",       "Minuman", 45000, 32000, "Bar Matcha",    6),
    ("M06", "Hojicha Latte",           "Minuman", 27000,  8500, "Bar Matcha",    4),
    ("M07", "Matcha Affogato",         "Minuman", 36000, 17000, "Bar Matcha",    5),
    ("M08", "Es Teh Melati",           "Minuman", 15000,  3500, "Bar Matcha",    3),
    ("M09", "Matcha Tiramisu",         "Dessert", 38000, 18000, "Dapur Dessert", 8),
    ("M10", "Matcha Basque Cheesecake","Dessert", 42000, 22000, "Dapur Dessert", 8),
    ("M11", "Mochi Matcha",            "Dessert", 26000, 10000, "Dapur Dessert", 6),
    ("M12", "Matcha Croffle",          "Dessert", 36000, 15000, "Dapur Dessert", 10),
    ("M13", "Matcha Soft Serve",       "Dessert", 24000,  9000, "Dapur Dessert", 5),
    ("M14", "Katsu Sando",             "Makanan", 40000, 20000, "Dapur Ringan",  12),
    ("M15", "Onigiri Salmon Mayo",     "Makanan", 24000, 11000, "Dapur Ringan",  7),
    ("M16", "Chicken Karaage",         "Makanan", 32000, 16000, "Dapur Ringan",  10),
    ("M17", "Kentang Goreng Nori",     "Makanan", 22000,  7000, "Dapur Ringan",  8),
]
menu_cost = pd.DataFrame(menu_data, columns=[
    "menu_id", "nama_menu", "kategori", "harga_jual", "food_cost", "station", "waktu_standar_menit"
])

# 4. INVENTORY (satu baris per bahan per cabang)
items = [
    # nama, satuan, harga_per_satuan, stok_minimum, bahan_matcha
    ("Matcha Ceremonial Grade", "kg",    1200000,  2, True),
    ("Matcha Culinary Grade",   "kg",     650000,  3, True),
    ("Susu Segar",              "liter",   18000, 20, False),
    ("Susu Oat",                "liter",   45000, 10, False),
    ("Whipped Cream",           "liter",   60000,  6, False),
    ("Tepung Mochi",            "kg",      30000,  5, False),
    ("Stroberi",                "kg",      70000,  4, False),
    ("Ayam Fillet",             "kg",      45000,  6, False),
    ("Roti Shokupan",           "loaf",    25000, 10, False),
    ("Salmon",                  "kg",     180000,  3, False),
]
rows = []
for b in branches["branch_id"]:
    for idx, (nama, satuan, harga, minimum, is_matcha) in enumerate(items, start=1):
        faktor = rng.uniform(0.5, 1.6) if is_matcha else rng.uniform(0.8, 3.0)
        rows.append({
            "item_id": f"{b}-I{idx:02d}",
            "branch_id": b,
            "nama_item": nama,
            "satuan": satuan,
            "stok_saat_ini": round(minimum * faktor, 1),
            "stok_minimum": minimum,
            "harga_per_satuan": harga,
        })
inventory = pd.DataFrame(rows)

# SIMPAN
branches.to_csv(RAW / "branches.csv", index=False)
tables.to_csv(RAW / "tables.csv", index=False)
menu_cost.to_csv(RAW / "menu_cost.csv", index=False)
inventory.to_csv(RAW / "inventory.csv", index=False)

print("branches :", len(branches), "baris")
print("tables   :", len(tables), "baris")
print("menu_cost:", len(menu_cost), "baris")
print("inventory:", len(inventory), "baris")
print("File tersimpan di:", RAW)