import streamlit as st
import pandas as pd

# Pengaturan halaman
st.set_page_config(page_title="Dashboard Pengeluaran Bulanan", layout="wide")


@st.cache_data
def muat_data(path):
    """Membaca file CSV sekali saja (di-cache) dan merapikan tipe data."""
    df = pd.read_csv(path)
    df["tanggal"] = pd.to_datetime(df["tanggal"]).dt.date  # buang jam 00:00:00
    df.index = df.index + 1  # nomor baris mulai dari 1
    return df


def filter_data(df, daftar_bulan, daftar_kategori):
    """Menyaring data berdasarkan bulan dan kategori yang dipilih."""
    hasil = df[df["bulan"].isin(daftar_bulan)]
    hasil = hasil[hasil["kategori"].isin(daftar_kategori)]
    return hasil


def format_rupiah(angka):
    """Mengubah angka 1500000 menjadi 'Rp 1.500.000'."""
    return "Rp " + f"{int(angka):,}".replace(",", ".")

st.title("Dashboard Pengeluaran Bulanan")
st.caption("Memantau ke mana uang saya pergi setiap bulan")

df = muat_data("pengeluaran.csv")

st.sidebar.header("Filter")
semua_bulan = list(df["bulan"].unique())
semua_kategori = sorted(df["kategori"].unique())

pilihan_bulan = st.sidebar.multiselect(
    "Bulan", semua_bulan, default=semua_bulan
)
pilihan_kategori = st.sidebar.multiselect(
    "Kategori", semua_kategori, default=semua_kategori
)

data = filter_data(df, pilihan_bulan, pilihan_kategori)

if len(data) == 0:
    # Mencegah metric berisi nan jika filter kosong
    st.warning("Tidak ada data untuk filter yang dipilih.")
else:
    # Metric
    kol1, kol2, kol3 = st.columns(3)
    kol1.metric("Total pengeluaran", format_rupiah(data["jumlah"].sum()))
    kol2.metric("Rata-rata per transaksi", format_rupiah(data["jumlah"].mean()))
    kol3.metric("Pengeluaran terbesar", format_rupiah(data["jumlah"].max()))

    # Tab tabel dan grafik
    tab1, tab2, tab3 = st.tabs(["Tabel", "Per Kategori", "Per Bulan"])

    with tab1:
        st.dataframe(data, use_container_width=True)

    with tab2:
        per_kategori = data.groupby("kategori")["jumlah"].sum()
        st.bar_chart(per_kategori)

    with tab3:
        per_bulan = data.groupby("bulan", sort=False)["jumlah"].sum()
        st.bar_chart(per_bulan)