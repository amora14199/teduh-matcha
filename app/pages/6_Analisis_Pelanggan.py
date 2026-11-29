import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
from wordcloud import WordCloud
from utils import gaya_halaman, sidebar_dan_filter, HIJAU, PALET

st.set_page_config(page_title="Teduh Matcha | Analisis Pelanggan", page_icon="🍵", layout="wide")
gaya_halaman()
d = sidebar_dan_filter()
it, fb = d["items"], d["feedback"]

st.title("Alur Proses dan Analisis Pelanggan")

# ---------- Kualitatif 1: diagram alur proses ----------
st.subheader("Alur proses bisnis: pesanan masuk hingga pembayaran")
dot = """
digraph alur {
  rankdir=LR;
  bgcolor="transparent";
  node [shape=box, style="rounded,filled", fillcolor="#E4EFD7", color="#4F7942",
        fontname="Helvetica", fontsize=12];
  edge [color="#3A3A32", fontname="Helvetica", fontsize=11];
  mulai  [label="Pelanggan memesan"];
  catat  [label="Kasir mencatat pesanan"];
  tipe   [label="Tipe pesanan?", shape=diamond, fillcolor="#F6F1E3"];
  meja   [label="Alokasi meja"];
  kemas  [label="Pesanan dikemas"];
  dapur  [label="Diteruskan ke station:\\nBar Matcha / Dapur Dessert / Dapur Ringan"];
  saji   [label="Disajikan atau diserahkan"];
  bayar  [label="Pembayaran:\\nQRIS, Tunai, Debit, E-Wallet"];
  ulasan [label="Ulasan pelanggan\\n(opsional)", fillcolor="#FFFFFF"];
  mulai -> catat -> tipe;
  tipe -> meja  [label="Dine-in"];
  tipe -> kemas [label="Takeaway / Delivery"];
  meja -> dapur;
  kemas -> dapur;
  dapur -> saji -> bayar -> ulasan;
}
"""
st.graphviz_chart(dot, width="stretch")
st.caption("Setiap tahap sesuai kolom data: tipe_pesanan, table_id, station, waktu_persiapan_menit, "
           "metode_bayar, dan tabel feedback.")

# ---------- Kualitatif 2: word cloud ----------
st.subheader("Word cloud komentar pelanggan")
teks = " ".join(fb["komentar"].dropna().astype(str))
if len(teks.split()) < 5:
    st.info("Komentar terlalu sedikit untuk filter ini. Ubah filter di sisi kiri.")
else:
    wc = WordCloud(width=900, height=380, background_color="#F6F1E3", colormap="Greens",
                   collocations=False, random_state=42).generate(teks)
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.imshow(wc, interpolation="bilinear")
    ax.axis("off")
    fig.patch.set_alpha(0)
    st.pyplot(fig)
    plt.close(fig)
st.caption("Catatan: komentar pada dataset ini sintetis (dibuat dari beberapa kalimat templat), "
           "sehingga word cloud ini mendemonstrasikan teknik, bukan temuan tentang pelanggan nyata.")

# ---------- Kuantitatif: histogram dan box plot ----------
kiri, kanan = st.columns(2)
with kiri:
    st.subheader("Distribusi waktu persiapan (histogram + KDE)")
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.histplot(it["waktu_persiapan_menit"], bins=30, kde=True, color=HIJAU, ax=ax)
    ax.set_xlabel("Waktu persiapan (menit)")
    ax.set_ylabel("Jumlah item")
    sns.despine(ax=ax)
    fig.patch.set_alpha(0)
    ax.set_facecolor("none")
    st.pyplot(fig)
    plt.close(fig)
    st.caption(f"Median {it['waktu_persiapan_menit'].median():.1f} menit; "
               f"95% item selesai dalam {it['waktu_persiapan_menit'].quantile(0.95):.1f} menit.")

with kanan:
    st.subheader("Sebaran waktu persiapan per station (box plot)")
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.boxplot(data=it, x="station", y="waktu_persiapan_menit", hue="station",
                palette=PALET[:3], legend=False, ax=ax)
    ax.set_xlabel("Station")
    ax.set_ylabel("Waktu persiapan (menit)")
    sns.despine(ax=ax)
    fig.patch.set_alpha(0)
    ax.set_facecolor("none")
    st.pyplot(fig)
    plt.close(fig)
    st.caption("Titik di luar kotak adalah nilai yang jauh dari sebaran umum, sebagian besar terjadi saat jam puncak.")