import plotly.express as px
import streamlit as st
from utils import gaya_halaman, sidebar_dan_filter, rupiah, persen, PALET

st.set_page_config(page_title="Teduh Matcha | Food Cost & Profit", page_icon="🍵", layout="wide")
gaya_halaman()
d = sidebar_dan_filter()
it = d["items"]

mt = (it.groupby(["nama_menu", "kategori"], as_index=False)
        .agg(porsi=("qty", "sum"), omzet=("subtotal", "sum"), profit=("profit", "sum")))
mt["margin_pct"] = (mt["profit"] / mt["omzet"] * 100).round(1)

st.title("Food Cost & Profit")
st.caption("Profit = jumlah porsi × (harga jual − food cost). Margin = profit ÷ omzet.")

k1, k2, k3 = st.columns(3)
k1.metric("Total profit kotor", rupiah(mt["profit"].sum()))
k2.metric("Margin kotor", persen(mt["profit"].sum() / mt["omzet"].sum() * 100))
k3.metric("Menu penyumbang profit terbesar", mt.loc[mt["profit"].idxmax(), "nama_menu"])

st.subheader("Popularitas vs margin")
fig = px.scatter(mt, x="porsi", y="margin_pct", size="omzet", color="kategori",
                 text="nama_menu", hover_name="nama_menu", size_max=45,
                 color_discrete_sequence=PALET,
                 labels={"porsi": "Porsi terjual", "margin_pct": "Margin (%)", "kategori": "Kategori"})
fig.update_traces(textposition="top center")
fig.add_hline(y=mt["margin_pct"].median(), line_dash="dot", line_color="gray")
fig.add_vline(x=mt["porsi"].median(), line_dash="dot", line_color="gray")
fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                  margin=dict(t=10, b=10), height=520)
st.plotly_chart(fig, width="stretch")
st.caption("Garis putus-putus = nilai tengah (median). Menu di kanan bawah laris tetapi bermargin rendah, "
           "sehingga paling layak dievaluasi harga atau resepnya.")

kiri, kanan = st.columns(2)
with kiri:
    st.subheader("Margin per menu")
    fig = px.bar(mt.sort_values("margin_pct"), x="margin_pct", y="nama_menu", orientation="h",
                 color="kategori", color_discrete_sequence=PALET, text="margin_pct",
                 labels={"margin_pct": "Margin (%)", "nama_menu": "", "kategori": "Kategori"})
    fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      margin=dict(t=10, b=10), height=520)
    st.plotly_chart(fig, width="stretch")

with kanan:
    st.subheader("Profit per kategori")
    kat = mt.groupby("kategori", as_index=False)["profit"].sum()
    kat["label"] = kat["profit"].apply(rupiah)
    fig = px.bar(kat, x="kategori", y="profit", text="label", color="kategori",
                 color_discrete_sequence=PALET,
                 labels={"kategori": "Kategori", "profit": "Profit (Rp)"})
    fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      margin=dict(t=10, b=10), showlegend=False, height=520)
    st.plotly_chart(fig, width="stretch")