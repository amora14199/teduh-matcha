from pathlib import Path
import pandas as pd
import streamlit as st

BASE = Path(__file__).resolve().parent.parent
CLEAN = BASE / "data" / "clean"

HIJAU = "#4F7942"
HIJAU_MUDA = "#A8C686"
PALET = ["#4F7942", "#A8C686", "#E3A857", "#8B6F47", "#C0504D"]


def rupiah(x):
    return "Rp{:,.0f}".format(x).replace(",", ".")


def persen(x):
    return "{:.1f}%".format(x).replace(".", ",")


def gaya_halaman():
    st.markdown("""
    <style>
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border-left: 6px solid #4F7942;
        padding: 14px 16px;
        border-radius: 10px;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
    }
    h1, h2, h3 { color: #4F7942; }
    div[data-testid="stMetricValue"] { font-size: 1.7rem; }
    </style>
    """, unsafe_allow_html=True)


@st.cache_data
def muat_data():
    d = {}
    d["orders"] = pd.read_csv(CLEAN / "orders_clean.csv", parse_dates=["waktu_order"])
    d["orders"]["tanggal"] = d["orders"]["waktu_order"].dt.date
    d["items"] = pd.read_csv(CLEAN / "order_items_clean.csv")
    d["menu"] = pd.read_csv(CLEAN / "menu_cost_clean.csv")
    d["inventory"] = pd.read_csv(CLEAN / "inventory_clean.csv")
    d["okupansi"] = pd.read_csv(CLEAN / "okupansi_per_jam.csv")
    d["okupansi"]["tanggal"] = pd.to_datetime(d["okupansi"]["tanggal"]).dt.date
    d["feedback"] = pd.read_csv(CLEAN / "feedback_clean.csv")
    d["tables"] = pd.read_csv(CLEAN / "tables_clean.csv")
    br = pd.read_csv(CLEAN / "branches_clean.csv")
    br["cabang"] = br["nama"].str.replace("Teduh Matcha ", "", regex=False)
    d["branches"] = br
    return d


def sidebar_dan_filter():
    """Menampilkan filter di sidebar dan mengembalikan data yang sudah difilter."""
    data = muat_data()
    orders, br = data["orders"], data["branches"]

    st.sidebar.markdown("## 🍵 Teduh Matcha")
    st.sidebar.caption("Hijau yang menenangkan")
    st.sidebar.markdown("### Filter")

    tmin, tmax = orders["tanggal"].min(), orders["tanggal"].max()
    rentang = st.sidebar.date_input("Rentang tanggal", value=(tmin, tmax),
                                    min_value=tmin, max_value=tmax, key="f_tanggal")
    if not (isinstance(rentang, (tuple, list)) and len(rentang) == 2):
        st.info("Pilih tanggal awal dan tanggal akhir pada filter di sisi kiri.")
        st.stop()
    awal, akhir = rentang

    semua_cabang = br["cabang"].tolist()
    cabang_pilih = st.sidebar.multiselect("Cabang", semua_cabang, default=semua_cabang, key="f_cabang")
    semua_tipe = ["Dine-in", "Takeaway", "Delivery"]
    tipe_pilih = st.sidebar.multiselect("Tipe pesanan", semua_tipe, default=semua_tipe, key="f_tipe")

    ids = br.loc[br["cabang"].isin(cabang_pilih), "branch_id"].tolist()
    peta_cabang = dict(zip(br["branch_id"], br["cabang"]))

    o = orders[(orders["tanggal"] >= awal) & (orders["tanggal"] <= akhir)
               & orders["branch_id"].isin(ids) & orders["tipe_pesanan"].isin(tipe_pilih)].copy()
    if o.empty:
        st.warning("Tidak ada data untuk kombinasi filter ini. Ubah filter di sisi kiri.")
        st.stop()
    o["cabang"] = o["branch_id"].map(peta_cabang)
    id_order = set(o["order_id"])

    hasil = dict(data)
    hasil["orders"] = o
    hasil["items"] = data["items"][data["items"]["order_id"].isin(id_order)]
    hasil["feedback"] = data["feedback"][data["feedback"]["order_id"].isin(id_order)]
    hasil["inventory"] = data["inventory"][data["inventory"]["branch_id"].isin(ids)]
    hasil["okupansi"] = data["okupansi"][(data["okupansi"]["tanggal"] >= awal)
                                         & (data["okupansi"]["tanggal"] <= akhir)
                                         & data["okupansi"]["branch_id"].isin(ids)]
    hasil["branches"] = br[br["branch_id"].isin(ids)]
    hasil["tables"] = data["tables"][data["tables"]["branch_id"].isin(ids)]
    hasil["peta_cabang"] = peta_cabang
    hasil["periode"] = (awal, akhir)
    return hasil


def buat_insight(d):
    """Insight otomatis dari data yang sedang difilter. Mengembalikan list (level, teks)."""
    hasil = []
    o, it, inv, fb = d["orders"], d["items"], d["inventory"], d["feedback"]
    cab = d["peta_cabang"]

    # 1. Stok kritis
    kritis = inv[inv["status_stok"] == "Kritis"]
    if len(kritis):
        daftar = ", ".join(f"{r.nama_item} ({cab[r.branch_id]})" for r in kritis.itertuples())
        hasil.append(("bahaya", f"**Stok kritis:** {len(kritis)} bahan di bawah batas minimum: {daftar}."))
    else:
        hasil.append(("sukses", "**Stok aman:** tidak ada bahan di bawah batas minimum."))

    # 2. Station paling lambat saat jam puncak
    x = it.merge(o[["order_id", "jam_puncak"]], on="order_id")
    p = x[x["jam_puncak"]]
    if len(p):
        r = p.groupby("station")["terlambat"].mean().sort_values(ascending=False)
        hasil.append(("peringatan",
                      f"**Station paling lambat saat jam puncak:** {r.index[0]} "
                      f"({persen(r.iloc[0] * 100)} item melewati batas waktu)."))

    # 3. Menu bermargin terendah
    mt = it.groupby("nama_menu").agg(porsi=("qty", "sum"), subtotal=("subtotal", "sum"), profit=("profit", "sum"))
    mt["margin_pct"] = mt["profit"] / mt["subtotal"] * 100
    mt = mt.sort_values("margin_pct")
    nama, low = mt.index[0], mt.iloc[0]
    if low["margin_pct"] < 35:
        hasil.append(("peringatan",
                      f"**Margin rendah:** {nama} hanya {persen(low['margin_pct'])}, "
                      f"terjual {int(low['porsi'])} porsi. Pertimbangkan evaluasi harga atau resep."))
    else:
        hasil.append(("info", f"**Margin menu terendah:** {nama} ({persen(low['margin_pct'])}), masih di atas batas 35%."))

    # 4. Cabang dan jam tersibuk
    om = o.groupby("branch_id")["total_order"].sum()
    jam = o.groupby("jam").size()
    hasil.append(("info",
                  f"**Tersibuk:** cabang {cab[om.idxmax()]} (omzet {rupiah(om.max())}). "
                  f"Jam terpadat pukul {int(jam.idxmax()):02d}.00 ({int(jam.max())} pesanan), "
                  f"tersepi pukul {int(jam.idxmin()):02d}.00."))

    # 5. Rating: pesanan terlambat vs tepat waktu
    f = fb.merge(o[["order_id", "ada_terlambat"]], on="order_id")
    g = f.groupby("ada_terlambat")["rating"].mean()
    if set(g.index) == {True, False}:
        hasil.append(("info",
                      f"**Dampak keterlambatan:** rating pesanan tepat waktu {g[False]:.2f}, "
                      f"pesanan terlambat {g[True]:.2f}."))
    return hasil


def tampilkan_insight(daftar):
    for level, teks in daftar:
        if level == "bahaya":
            st.error(teks)
        elif level == "peringatan":
            st.warning(teks)
        elif level == "sukses":
            st.success(teks)
        else:
            st.info(teks)