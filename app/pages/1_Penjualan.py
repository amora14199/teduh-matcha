import plotly.express as px
import streamlit as st
from utils import gaya_halaman, sidebar_dan_filter, rupiah, HIJAU, HIJAU_MUDA

st.set_page_config(page_title="Teduh Matcha | Penjualan", page_icon="🍵", layout="wide")
gaya_halaman()
d = sidebar_dan_filter()
o, it = d["orders"], d["items"]

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

st.title("Penjualan")
awal, akhir = d["periode"]
st.caption(f"Periode {awal:%d %b %Y} sampai {akhir:%d %b %Y}")

# ---------- Heatmap hari x jam ----------
st.subheader("Kepadatan pesanan: hari × jam")
pivot = (o.pivot_table(index="hari", columns="jam", values="order_id", aggfunc="count")
           .reindex(index=HARI, columns=list(range(9, 21))).fillna(0))
fig = px.imshow(pivot, aspect="auto",
                color_continuous_scale=["#F6F1E3", "#A8C686", "#4F7942"],
                labels=dict(x="Jam", y="Hari", color="Jumlah pesanan"))
fig.update_xaxes(dtick=1)
fig.update_layout(margin=dict(t=20, b=20), paper_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig, width="stretch")

# ---------- Menu terlaris dan metode bayar ----------
kiri, kanan = st.columns(2)
with kiri:
    st.subheader("10 menu terlaris (porsi)")
    top = (it.groupby("nama_menu", as_index=False)["qty"].sum()
             .rename(columns={"qty": "porsi"})
             .sort_values("porsi", ascending=False).head(10))
    fig = px.bar(top.sort_values("porsi"), x="porsi", y="nama_menu", orientation="h",
                 text="porsi", color_discrete_sequence=[HIJAU],
                 labels={"porsi": "Porsi terjual", "nama_menu": ""})
    fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      margin=dict(t=10, b=10))
    st.plotly_chart(fig, width="stretch")

with kanan:
    st.subheader("Metode pembayaran (jumlah pesanan)")
    mb = o["metode_bayar"].value_counts().reset_index()
    mb.columns = ["metode_bayar", "pesanan"]
    fig = px.bar(mb, x="metode_bayar", y="pesanan", text="pesanan",
                 color_discrete_sequence=[HIJAU_MUDA],
                 labels={"metode_bayar": "Metode", "pesanan": "Jumlah pesanan"})
    fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      margin=dict(t=10, b=10))
    st.plotly_chart(fig, width="stretch")

# ---------- Omzet per tipe pesanan ----------
st.subheader("Omzet per tipe pesanan")
tp = o.groupby("tipe_pesanan", as_index=False)["total_order"].sum()
tp["label"] = tp["total_order"].apply(rupiah)
fig = px.bar(tp, x="tipe_pesanan", y="total_order", text="label",
             color_discrete_sequence=[HIJAU],
             labels={"tipe_pesanan": "Tipe pesanan", "total_order": "Omzet (Rp)"})
fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                  margin=dict(t=10, b=10), height=320)
st.plotly_chart(fig, width="stretch")