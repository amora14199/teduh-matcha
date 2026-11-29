import plotly.express as px
import streamlit as st
from utils import (gaya_halaman, sidebar_dan_filter, rupiah, persen,
                   buat_insight, tampilkan_insight, PALET, HIJAU)

st.set_page_config(page_title="Teduh Matcha | Overview", page_icon="🍵", layout="wide")
gaya_halaman()
d = sidebar_dan_filter()
o, fb = d["orders"], d["feedback"]

st.title("🍵 Teduh Matcha: Dashboard Manajemen")
awal, akhir = d["periode"]
st.caption(f"Hijau yang menenangkan | Periode {awal:%d %b %Y} sampai {akhir:%d %b %Y} | "
           f"{len(d['branches'])} cabang")

# ---------- 6 KPI ----------
omzet = o["total_order"].sum()
k1, k2, k3 = st.columns(3)
k1.metric("Total omzet", rupiah(omzet))
k2.metric("Jumlah pesanan", f"{len(o):,}".replace(",", "."))
k3.metric("Rata-rata nilai pesanan", rupiah(o["total_order"].mean()))
k4, k5, k6 = st.columns(3)
k4.metric("Margin kotor", persen(o["profit_order"].sum() / omzet * 100))
k5.metric("Pesanan terlambat", persen(o["ada_terlambat"].mean() * 100))
k6.metric("Rating rata-rata", f"{fb['rating'].mean():.2f} / 5" if len(fb) else "-")

# ---------- Tren omzet harian ----------
st.subheader("Tren omzet harian per cabang")
tren = o.groupby(["tanggal", "cabang"], as_index=False)["total_order"].sum()
fig = px.line(tren, x="tanggal", y="total_order", color="cabang", markers=True,
              color_discrete_sequence=PALET,
              labels={"tanggal": "Tanggal", "total_order": "Omzet (Rp)", "cabang": "Cabang"})
fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                  legend_title_text="", margin=dict(t=20, b=20))
st.plotly_chart(fig, width="stretch")

# ---------- Insight dan peta ----------
kiri, kanan = st.columns([1, 1])
with kiri:
    st.subheader("Insight otomatis")
    tampilkan_insight(buat_insight(d))

with kanan:
    st.subheader("Peta cabang (ukuran titik = omzet)")
    pb = o.groupby("branch_id", as_index=False).agg(omzet=("total_order", "sum"),
                                                    pesanan=("order_id", "count"))
    pb = pb.merge(d["branches"], on="branch_id")
    peta = px.scatter_map(pb, lat="latitude", lon="longitude", size="omzet",
                          hover_name="nama",
                          hover_data={"omzet": ":,.0f", "pesanan": True,
                                      "latitude": False, "longitude": False},
                          color_discrete_sequence=[HIJAU], zoom=11, size_max=40,
                          map_style="open-street-map", height=420)
    peta.update_layout(margin=dict(t=0, b=0, l=0, r=0))
    st.plotly_chart(peta, width="stretch")