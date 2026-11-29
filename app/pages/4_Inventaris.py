import plotly.express as px
import streamlit as st
from utils import gaya_halaman, sidebar_dan_filter, rupiah, PALET

st.set_page_config(page_title="Teduh Matcha | Inventaris", page_icon="🍵", layout="wide")
gaya_halaman()
d = sidebar_dan_filter()

inv = d["inventory"].copy()
inv["cabang"] = inv["branch_id"].map(d["peta_cabang"])
inv["rasio_stok"] = (inv["stok_saat_ini"] / inv["stok_minimum"] * 100).round(0)

st.title("Inventaris")
st.caption("Stok adalah kondisi saat ini (satu potret), jadi tidak berubah mengikuti rentang tanggal. "
           "Status: Kritis = di bawah batas minimum, Waspada = sampai 125% batas minimum, Aman = di atasnya.")

k1, k2, k3 = st.columns(3)
k1.metric("Bahan kritis", int((inv["status_stok"] == "Kritis").sum()))
k2.metric("Bahan waspada", int((inv["status_stok"] == "Waspada").sum()))
k3.metric("Nilai total stok", rupiah(inv["nilai_stok"].sum()))

st.subheader("Stok terhadap batas minimum (100% = batas minimum)")
fig = px.bar(inv, x="nama_item", y="rasio_stok", color="cabang", barmode="group",
             color_discrete_sequence=PALET,
             labels={"nama_item": "Bahan", "rasio_stok": "Stok ÷ minimum (%)", "cabang": "Cabang"})
fig.add_hline(y=100, line_dash="dash", line_color="#C0504D", annotation_text="Batas minimum")
fig.update_xaxes(tickangle=-30)
fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                  legend_title_text="", margin=dict(t=10, b=10))
st.plotly_chart(fig, width="stretch")

st.subheader("Bahan yang perlu diperhatikan")
perlu = inv[inv["status_stok"] != "Aman"].sort_values("rasio_stok")
if perlu.empty:
    st.success("Semua bahan berstatus Aman.")
else:
    tabel = perlu[["cabang", "nama_item", "satuan", "stok_saat_ini", "stok_minimum", "status_stok"]].copy()
    tabel.columns = ["Cabang", "Bahan", "Satuan", "Stok saat ini", "Stok minimum", "Status"]
    st.dataframe(tabel, hide_index=True, width="stretch")