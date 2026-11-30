import plotly.express as px
import streamlit as st
from utils import (gaya_halaman, sidebar_dan_filter, hero, kpi_card, rupiah, persen,
                   buat_insight, tampilkan_insight, PALET, HIJAU)

st.set_page_config(page_title="Teduh Matcha | Overview", page_icon="🍵", layout="wide")
gaya_halaman()
d = sidebar_dan_filter()
o, fb = d["orders"], d["feedback"]
awal, akhir = d["periode"]

hero("Teduh Matcha",
     "Hijau yang menenangkan. Dashboard manajemen restoran.",
     [f"{awal:%d %b %Y} sampai {akhir:%d %b %Y}", f"{len(d['branches'])} cabang di Padang"])

# ---------- 6 KPI ----------
omzet = o["total_order"].sum()
n_hari = o["tanggal"].nunique()
pct_telat = o["ada_terlambat"].mean() * 100

c1, c2, c3 = st.columns(3)
with c1:
    kpi_card("💰", "Total omzet", rupiah(omzet), f"{n_hari} hari | {len(d['branches'])} cabang", "#E4EFD7")
with c2:
    kpi_card("🧾", "Jumlah pesanan", f"{len(o):,}".replace(",", "."),
             f"rata-rata {len(o) / n_hari:.0f} pesanan per hari", "#FFF4E0")
with c3:
    kpi_card("🛍️", "Rata-rata nilai pesanan", rupiah(o["total_order"].mean()), "per pesanan", "#E8E4F5")
c4, c5, c6 = st.columns(3)
with c4:
    kpi_card("📈", "Margin kotor", persen(o["profit_order"].sum() / omzet * 100),
             "profit dibagi omzet", "#E4EFD7")
with c5:
    kpi_card("⏱️", "Pesanan terlambat", persen(pct_telat),
             f"{int(o['ada_terlambat'].sum())} pesanan | tepat waktu {persen(100 - pct_telat)}", "#FBE9E7")
with c6:
    if len(fb):
        kpi_card("⭐", "Rating rata-rata", f"{fb['rating'].mean():.2f} / 5", f"dari {len(fb)} ulasan", "#FFF4E0")
    else:
        kpi_card("⭐", "Rating rata-rata", "-", "belum ada ulasan", "#FFF4E0")

# ---------- Tren omzet dan insight ----------
kiri, kanan = st.columns([2, 1])
with kiri:
    with st.container(border=True):
        st.subheader("Tren omzet harian per cabang")
        tren = o.groupby(["tanggal", "cabang"], as_index=False)["total_order"].sum()
        fig = px.line(tren, x="tanggal", y="total_order", color="cabang", markers=True,
                      color_discrete_sequence=PALET,
                      labels={"tanggal": "Tanggal", "total_order": "Omzet (Rp)", "cabang": "Cabang"})
        fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                          legend_title_text="", margin=dict(t=10, b=10), height=430)
        st.plotly_chart(fig, width="stretch")

with kanan:
    with st.container(border=True):
        st.subheader("💡 Insight otomatis")
        tampilkan_insight(buat_insight(d))

# ---------- Peta dan kinerja cabang ----------
kiri, kanan = st.columns([3, 2])
with kiri:
    with st.container(border=True):
        st.subheader("Peta cabang (ukuran titik = omzet)")
        pb = o.groupby("branch_id", as_index=False).agg(omzet=("total_order", "sum"),
                                                        pesanan=("order_id", "count"))
        pb = pb.merge(d["branches"], on="branch_id")
        peta = px.scatter_map(pb, lat="latitude", lon="longitude", size="omzet",
                              hover_name="nama",
                              hover_data={"omzet": ":,.0f", "pesanan": True,
                                          "latitude": False, "longitude": False},
                              color_discrete_sequence=[HIJAU], zoom=11, size_max=40,
                              map_style="open-street-map", height=400)
        peta.update_layout(margin=dict(t=0, b=0, l=0, r=0))
        st.plotly_chart(peta, width="stretch")

with kanan:
    with st.container(border=True):
        st.subheader("Kinerja cabang")
        kc = o.groupby("cabang", as_index=False).agg(omzet=("total_order", "sum"),
                                                     pesanan=("order_id", "count"),
                                                     profit=("profit_order", "sum"))
        kc["margin"] = kc["profit"] / kc["omzet"] * 100
        kc = kc.sort_values("omzet", ascending=False)
        tabel = kc.assign(Omzet=kc["omzet"].apply(rupiah), Margin=kc["margin"].apply(persen))
        tabel = tabel.rename(columns={"cabang": "Cabang", "pesanan": "Pesanan"})[
            ["Cabang", "Omzet", "Pesanan", "Margin"]]
        st.dataframe(tabel, hide_index=True, width="stretch")
        st.caption("Urut dari omzet tertinggi.")