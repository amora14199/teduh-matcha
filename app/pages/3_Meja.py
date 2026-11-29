import plotly.express as px
import streamlit as st
from utils import gaya_halaman, sidebar_dan_filter, persen, PALET, HIJAU

st.set_page_config(page_title="Teduh Matcha | Meja", page_icon="🍵", layout="wide")
gaya_halaman()
d = sidebar_dan_filter()

ok = d["okupansi"].copy()
ok["cabang"] = ok["branch_id"].map(d["peta_cabang"])

st.title("Meja")
st.caption("Okupansi = jumlah meja yang memiliki pesanan Dine-in pada jam tersebut ÷ total meja cabang. "
           "Halaman ini hanya menghitung Dine-in, jadi filter Tipe pesanan tidak memengaruhinya.")

per_jam = ok.groupby("jam")["okupansi_pct"].mean()
k1, k2, k3 = st.columns(3)
k1.metric("Total meja", f"{len(d['tables'])}")
k2.metric("Rata-rata okupansi", persen(ok["okupansi_pct"].mean()))
k3.metric("Okupansi tertinggi", f"{persen(per_jam.max())}",
          help=f"Terjadi pada pukul {int(per_jam.idxmax()):02d}.00")

st.subheader("Rata-rata okupansi per jam")
bj = ok.groupby(["cabang", "jam"], as_index=False)["okupansi_pct"].mean()
fig = px.line(bj, x="jam", y="okupansi_pct", color="cabang", markers=True,
              color_discrete_sequence=PALET,
              labels={"jam": "Jam", "okupansi_pct": "Okupansi (%)", "cabang": "Cabang"})
fig.update_xaxes(dtick=1)
fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                  legend_title_text="", margin=dict(t=10, b=10))
st.plotly_chart(fig, width="stretch")

st.subheader("Rata-rata okupansi per cabang")
bc = ok.groupby("cabang", as_index=False)["okupansi_pct"].mean().round(1)
fig = px.bar(bc, x="cabang", y="okupansi_pct", text="okupansi_pct",
             color_discrete_sequence=[HIJAU],
             labels={"cabang": "Cabang", "okupansi_pct": "Okupansi (%)"})
fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                  margin=dict(t=10, b=10), height=320)
st.plotly_chart(fig, width="stretch")