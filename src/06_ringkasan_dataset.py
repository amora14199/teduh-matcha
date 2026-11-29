from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "reports"
OUT.mkdir(exist_ok=True)

deskripsi = {
    "branches": "Data 3 cabang beserta koordinat",
    "tables": "Data meja per cabang (kapasitas dan area)",
    "menu_cost": "Menu, harga jual, food cost, station, waktu standar",
    "inventory": "Stok bahan per cabang",
    "orders": "Pesanan (tanggal, cabang, tipe, metode bayar)",
    "order_items": "Item pada tiap pesanan (qty, harga, waktu persiapan)",
    "feedback": "Rating dan komentar pelanggan",
}

baris = []
for folder in ["raw", "clean"]:
    for f in sorted((BASE / "data" / folder).glob("*.csv")):
        df = pd.read_csv(f)
        stem = f.stem.replace("_clean", "")
        baris.append({
            "Folder": f"data/{folder}",
            "File": f.name,
            "Isi": deskripsi.get(stem, "Hasil pengolahan (metrik turunan atau log)"),
            "Jumlah baris": len(df),
            "Jumlah kolom": df.shape[1],
            "Kolom": ", ".join(df.columns),
        })

hasil = pd.DataFrame(baris)
hasil.to_csv(OUT / "lampiran_a_ringkasan_dataset.csv", index=False)
print(hasil[["Folder", "File", "Jumlah baris", "Jumlah kolom"]].to_string(index=False))
print("\nTersimpan di:", OUT / "lampiran_a_ringkasan_dataset.csv")