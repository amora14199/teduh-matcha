import html
import re
from pathlib import Path

import pandas as pd
import streamlit as st

BASE = Path(__file__).resolve().parent.parent
CLEAN = BASE / "data" / "clean"

# ---------- DESIGN TOKEN (Bab 5.3) ----------
BRAND = {
    "primary": "#4F7942",     # hijau matcha
    "secondary": "#A8C686",   # hijau muda
    "success": "#3E8E5A",
    "warning": "#E3A857",
    "danger": "#C0504D",
    "neutral": "#3A3A32",     # teks utama
    "dark": "#2F4A37",        # hijau tua (judul, sidebar)
    "darker": "#22382A",
    "hero_end": "#3D6B3C",
    "background": "#F6F1E3",  # krem
    "surface": "#FFFFFF",
    "tint": "#E4EFD7",
    "muted": "#5F5F54",
}
HIJAU = BRAND["primary"]
HIJAU_TUA = BRAND["dark"]
HIJAU_MUDA = BRAND["secondary"]
PALET = [BRAND["primary"], BRAND["secondary"], BRAND["warning"], "#8B6F47", BRAND["danger"]]


def rupiah(x):
    return "Rp{:,.0f}".format(x).replace(",", ".")


def persen(x):
    return "{:.1f}%".format(x).replace(".", ",")


CSS_TEMPLATE = """
<style>
.block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1350px; }
[data-testid="stMain"] h1, [data-testid="stMain"] h2, [data-testid="stMain"] h3 { color: %dark%; font-weight: 700; }
div[data-testid="stMetric"] { background: %surface%; border-left: 6px solid %primary%; padding: 14px 16px; border-radius: 14px; box-shadow: 0 2px 8px rgba(47,74,55,0.10); }
div[data-testid="stMetricValue"] { font-size: 1.6rem; }
.hero { position: relative; overflow: hidden; background: linear-gradient(135deg, %darker% 0%, %dark% 55%, %hero_end% 100%); color: %background%; padding: 28px 32px; border-radius: 22px; margin-bottom: 18px; box-shadow: 0 6px 18px rgba(47,74,55,0.25); }
.hero-ikon { position: absolute; right: 32px; top: 50%; transform: translateY(-50%); font-size: 5rem; opacity: 0.9; }
.hero-judul { font-size: 2.1rem; font-weight: 700; line-height: 1.2; }
.hero-sub { margin-top: 6px; color: %tint%; font-size: 1.02rem; }
.badge { display: inline-block; background: rgba(246,241,227,0.18); padding: 4px 12px; border-radius: 999px; font-size: 0.85rem; margin: 12px 8px 0 0; }
.kpi-card { display: flex; align-items: center; gap: 14px; background: %surface%; border-radius: 18px; padding: 16px 18px; box-shadow: 0 2px 10px rgba(47,74,55,0.10); margin-bottom: 12px; }
.kpi-ikon { width: 52px; height: 52px; border-radius: 14px; display: flex; align-items: center; justify-content: center; font-size: 1.6rem; flex-shrink: 0; }
.kpi-judul { font-size: 0.85rem; color: %muted%; }
.kpi-nilai { font-size: 1.6rem; font-weight: 700; color: %dark%; line-height: 1.2; }
.kpi-catatan { font-size: 0.78rem; color: %muted%; }
.insight { border-radius: 12px; padding: 10px 14px; margin-bottom: 10px; border-left: 5px solid; font-size: 0.92rem; color: %neutral%; line-height: 1.45; }
</style>
"""


def gaya_halaman():
    css = CSS_TEMPLATE
    for kunci, nilai in BRAND.items():
        css = css.replace(f"%{kunci}%", nilai)
    st.markdown(css, unsafe_allow_html=True)


def hero(judul, subjudul, lencana=()):
    badges = "".join(f'<span class="badge">{html.escape(b)}</span>' for b in lencana)
    st.markdown(
        '<div class="hero"><div class="hero-ikon">🍵</div>'
        f'<div class="hero-judul">{html.escape(judul)}</div>'
        f'<div class="hero-sub">{html.escape(subjudul)}</div>'
        f'<div>{badges}</div></div>',
        unsafe_allow_html=True)


def kpi_card(ikon, judul, nilai, catatan="", warna="#E4EFD7"):
    st.markdown(
        '<div class="kpi-card">'
        f'<div class="kpi-ikon" style="background:{warna}">{ikon}</div>'
        '<div>'
        f'<div class="kpi-judul">{html.escape(judul)}</div>'
        f'<div class="kpi-nilai">{html.escape(str(nilai))}</div>'
        f'<div class="kpi-catatan">{html.escape(catatan)}</div>'
        '</div></div>',
        unsafe_allow_html=True)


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

    # ----- Periode: pilihan cepat + tanggal sendiri -----
    tmin, tmax = orders["tanggal"].min(), orders["tanggal"].max()
    akhir_minggu1 = min(tmax, (pd.Timestamp(tmin) + pd.Timedelta(days=6)).date())
    awal_minggu2 = max(tmin, (pd.Timestamp(tmax) - pd.Timedelta(days=6)).date())

    label_semua = f"Semua data ({tmin:%d %b} sampai {tmax:%d %b})"
    label_akhir = f"7 hari terakhir ({awal_minggu2:%d %b} sampai {tmax:%d %b})"
    label_awal = f"7 hari pertama ({tmin:%d %b} sampai {akhir_minggu1:%d %b})"
    label_bebas = "Pilih tanggal sendiri"
    pilihan = {
        label_semua: (tmin, tmax),
        label_akhir: (awal_minggu2, tmax),
        label_awal: (tmin, akhir_minggu1),
    }
    preset = st.sidebar.selectbox("Periode", list(pilihan.keys()) + [label_bebas], key="f_periode")

    if preset == label_bebas:
        rentang = st.sidebar.date_input("Rentang tanggal", value=(tmin, tmax),
                                        min_value=tmin, max_value=tmax,
                                        format="DD/MM/YYYY", key="f_tanggal")
        if not (isinstance(rentang, (tuple, list)) and len(rentang) == 2):
            st.info("Pilih tanggal awal dan tanggal akhir pada filter di sisi kiri.")
            st.stop()
        awal, akhir = rentang
    else:
        awal, akhir = pilihan[preset]
    st.sidebar.caption(f"📅 {awal:%d %b %Y} sampai {akhir:%d %b %Y}")

    semua_cabang = br["cabang"].tolist()
    cabang_pilih = st.sidebar.multiselect("Cabang", semua_cabang, default=semua_cabang, key="f_cabang")

    semua_kat = sorted(data["items"]["kategori"].unique())
    kat_pilih = st.sidebar.multiselect("Kategori menu", semua_kat, default=semua_kat, key="f_kategori")

    semua_tipe = ["Dine-in", "Takeaway", "Delivery"]
    tipe_pilih = st.sidebar.multiselect("Tipe pesanan", semua_tipe, default=semua_tipe, key="f_tipe")
    st.sidebar.caption("Kategori menu memengaruhi omzet, margin, dan pesanan: hanya item kategori terpilih yang dihitung. "
                       "Data sintetis untuk keperluan akademik.")

    ids = br.loc[br["cabang"].isin(cabang_pilih), "branch_id"].tolist()
    peta_cabang = dict(zip(br["branch_id"], br["cabang"]))

    o = orders[(orders["tanggal"] >= awal) & (orders["tanggal"] <= akhir)
               & orders["branch_id"].isin(ids) & orders["tipe_pesanan"].isin(tipe_pilih)].copy()

    # ----- filter kategori menu: hitung ulang metrik per pesanan dari item terpilih -----
    items_f = data["items"][data["items"]["order_id"].isin(set(o["order_id"]))
                            & data["items"]["kategori"].isin(kat_pilih)]
    if set(kat_pilih) != set(semua_kat):
        agg = items_f.groupby("order_id").agg(total_order=("subtotal", "sum"),
                                              profit_order=("profit", "sum"),
                                              ada_terlambat=("terlambat", "max"))
        o = (o[o["order_id"].isin(agg.index)]
             .drop(columns=["total_order", "profit_order", "ada_terlambat"])
             .merge(agg, on="order_id", how="left"))

    if o.empty:
        st.warning("Tidak ada data untuk kombinasi filter ini. Ubah filter di sisi kiri.")
        st.stop()
    o["cabang"] = o["branch_id"].map(peta_cabang)
    id_order = set(o["order_id"])

    hasil = dict(data)
    hasil["orders"] = o
    hasil["items"] = items_f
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

    # 2. Tren omzet: paruh akhir periode vs paruh awal
    hari = sorted(o["tanggal"].unique())
    if len(hari) >= 4:
        h = len(hari) // 2
        per_hari = o.groupby("tanggal")["total_order"].sum()
        a = per_hari.loc[hari[:h]].sum()
        b = per_hari.loc[hari[-h:]].sum()
        if a > 0:
            delta = (b - a) / a * 100
            rentang_a = f"{hari[0]:%d %b} sampai {hari[h - 1]:%d %b}"
            rentang_b = f"{hari[-h]:%d %b} sampai {hari[-1]:%d %b}"
            if delta >= 0:
                hasil.append(("sukses",
                              f"**Omzet naik:** periode {rentang_b} {persen(delta)} lebih tinggi "
                              f"dibanding {rentang_a}."))
            else:
                hasil.append(("peringatan",
                              f"**Omzet turun:** periode {rentang_b} {persen(abs(delta))} lebih rendah "
                              f"dibanding {rentang_a}."))

    # 3. Station paling lambat saat jam puncak
    x = it.merge(o[["order_id", "jam_puncak"]], on="order_id")
    p = x[x["jam_puncak"]]
    if len(p):
        r = p.groupby("station")["terlambat"].mean().sort_values(ascending=False)
        hasil.append(("peringatan",
                      f"**Station paling lambat saat jam puncak:** {r.index[0]} "
                      f"({persen(r.iloc[0] * 100)} item melewati batas waktu)."))

    # 4. Menu bermargin terendah (batas kebijakan: 35%)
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

    # 5. Jam puncak (jendela 2 jam dengan pesanan terbanyak)
    cnt = o.groupby("jam").size().reindex(range(9, 21), fill_value=0)
    jendela = (cnt + cnt.shift(-1).fillna(0)).iloc[:-1]
    j = int(jendela.idxmax())
    porsi = jendela.max() / cnt.sum() * 100
    hasil.append(("info",
                  f"**Jam puncak:** pukul {j:02d}.00 sampai {j + 2:02d}.00 "
                  f"({persen(porsi)} dari seluruh pesanan). Pertimbangkan staf tambahan pada jam ini."))

    # 6. Cabang terbaik
    om = o.groupby("branch_id")["total_order"].sum()
    hasil.append(("info", f"**Cabang terbaik:** {cab[om.idxmax()]} dengan omzet {rupiah(om.max())}."))

    # 7. Rating: pesanan terlambat vs tepat waktu
    f = fb.merge(o[["order_id", "ada_terlambat"]], on="order_id")
    g = f.groupby("ada_terlambat")["rating"].mean()
    if set(g.index) == {True, False}:
        hasil.append(("info",
                      f"**Dampak keterlambatan:** rating pesanan tepat waktu {g[False]:.2f}, "
                      f"pesanan terlambat {g[True]:.2f}."))
    return hasil


GAYA_INSIGHT = {
    "bahaya": ("#FBE9E7", BRAND["danger"], "🚨"),
    "peringatan": ("#FFF4E0", BRAND["warning"], "⚠️"),
    "sukses": ("#E8F5E9", BRAND["success"], "✅"),
    "info": (BRAND["tint"], BRAND["primary"], "💡"),
}


def tampilkan_insight(daftar):
    for level, teks in daftar:
        bg, garis, ikon = GAYA_INSIGHT.get(level, GAYA_INSIGHT["info"])
        isi = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(teks))
        st.markdown(
            f'<div class="insight" style="background:{bg}; border-left-color:{garis}">{ikon} {isi}</div>',
            unsafe_allow_html=True)