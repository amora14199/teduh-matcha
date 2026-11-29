import plotly.express as px
import streamlit as st
from utils import gaya_halaman, sidebar_dan_filter, persen, HIJAU, HIJAU_MUDA

st.set_page_config(page_title="Teduh Matcha | Dapur", page_icon="🍵", layout="wide")
gaya_halaman()
d = sidebar_dan_filter()
o, it = d["orders"], d["items"]

x = it.merge(o[["order_id", "jam_puncak"]], on="order_id")
x["periode"] = x["jam_puncak"].map({True: "Jam puncak", False: "Di luar jam puncak"})

st.title("Dapur")
st.caption("Item dianggap terlambat jika waktu persiapannya melebihi 1,5 × waktu standar menu.")

lat = x.groupby("station")["terlambat"].mean()
k1, k2, k3 = st.columns(3)
k1.metric("Rata-rata waktu persiapan", f"{x['waktu_persiapan_menit'].mean():.1f} menit")
k2.metric("Item melewati batas waktu", persen(x["terlambat"].mean() * 100))
k3.metric("Station paling sering terlambat", lat.idxmax())

kiri, kanan = st.columns(2)
with kiri:
    st.subheader("Waktu persiapan: aktual vs standar")
    ws = x.groupby("station").agg(Aktual=("waktu_persiapan_menit", "mean"),
                                  Standar=("waktu_standar_menit", "mean")).reset_index()
    ws = ws.melt(id_vars="station", var_name="Jenis", value_name="menit").round(1)
    fig = px.bar(ws, x="station", y="menit", color="Jenis", barmode="group", text="menit",
                 color_discrete_map={"Aktual": HIJAU, "Standar": "#E3A857"},
                 labels={"station": "Station", "menit": "Rata-rata (menit)"})
    fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      margin=dict(t=10, b=10), legend_title_text="")
    st.plotly_chart(fig, width="stretch")

with kanan:
    st.subheader("Persentase item terlambat per station")
    tl = x.groupby(["station", "periode"], as_index=False)["terlambat"].mean()
    tl["persen_terlambat"] = (tl["terlambat"] * 100).round(1)
    fig = px.bar(tl, x="station", y="persen_terlambat", color="periode", barmode="group",
                 text="persen_terlambat",
                 color_discrete_map={"Jam puncak": "#C0504D", "Di luar jam puncak": HIJAU_MUDA},
                 labels={"station": "Station", "persen_terlambat": "Item terlambat (%)"})
    fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      margin=dict(t=10, b=10), legend_title_text="")
    st.plotly_chart(fig, width="stretch")

st.subheader("10 menu dengan keterlambatan tertinggi")
mn = (x.groupby(["nama_menu", "station"])
        .agg(jumlah_item=("terlambat", "size"), item_terlambat=("terlambat", "sum"))
        .reset_index())
mn["persen_terlambat"] = (mn["item_terlambat"] / mn["jumlah_item"] * 100).round(1)
mn = mn.sort_values("persen_terlambat", ascending=False).head(10)
mn.columns = ["Menu", "Station", "Jumlah item", "Item terlambat", "% terlambat"]
st.dataframe(mn, hide_index=True, width="stretch")