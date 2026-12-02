"""
app.py  --  Aplikasi web segmentasi pelanggan (Tahap 3)
---------------------------------------------------------
Menjalankan di komputer sendiri:
    pip install -r requirements.txt
    streamlit run app.py

Tiga aturan aplikasi yang dipatuhi berkas ini:
  1. Satu kasus, bukan satu berkas. Pengguna mengisi nilai untuk satu baris
     data, lalu menerima satu jawaban. Tidak ada unggahan CSV.
  2. Memberi informasi yang belum diketahui pengguna: segmen mana yang paling
     mirip dengan polanya, dan apa ciri segmen itu.
  3. Memakai scaler yang disimpan, dengan transform. Model tidak dilatih
     ulang di dalam aplikasi.
"""
from __future__ import annotations

import json

import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title='Segmentasi Pelanggan K-Means', layout='wide')


@st.cache_resource
def muat():
    model = joblib.load('model/model.pkl')
    scaler = joblib.load('model/scaler.pkl')
    fitur = joblib.load('model/fitur.pkl')
    with open('model/segmen.json', encoding='utf-8') as f:
        info = json.load(f)
    return model, scaler, fitur, info


try:
    model, scaler, fitur, info = muat()
except FileNotFoundError:
    st.error('Berkas model belum ada. Jalankan dulu: '
             'python tahap3_model_final.py')
    st.stop()

NAMA = info['nama_segmen']
# Saran tindakan diisi di sel 6.3. Dipakai .get agar aplikasi tetap berjalan
# pada segmen.json lama yang belum memuatnya.
TINDAKAN = info.get('tindakan_disarankan', {})
PROFIL = pd.DataFrame(info['profil_relatif'])      # baris fitur, kolom klaster
MASUKAN = {m['kolom']: m for m in info['masukan']}

"""
app.py
Aplikasi Analisis Properti Jabodetabek
"""

import streamlit as st


# =========================================================
# KONFIGURASI HALAMAN
# =========================================================

st.set_page_config(
    page_title="Analisis Properti Jabodetabek",
    page_icon="🏠",
    layout="wide"
)


# =========================================================
# HEADER
# =========================================================

st.title("Analisis Properti Jabodetabek")

st.write(
    "Platform analisis properti berbasis K-Means untuk membantu "
    "mengidentifikasi segmen properti berdasarkan karakteristik rumah."
)


# =========================================================
# HERO
# =========================================================

st.markdown(
    """
    ## Kenali Karakteristik Properti Anda

    Masukkan informasi properti yang ingin dianalisis untuk mengetahui
    segmen properti berdasarkan karakteristik rumah di wilayah Jabodetabek.
    """
)


# =========================================================
# INFORMASI FITUR
# =========================================================

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("🏠 Analisis Properti")
    st.write(
        "Masukkan karakteristik rumah seperti harga, luas tanah, "
        "luas bangunan, kamar, dan fasilitas."
    )

with col2:
    st.subheader("📊 Segmentasi K-Means")
    st.write(
        "Sistem menentukan segmen properti berdasarkan model "
        "K-Means yang telah dilatih."
    )

with col3:
    st.subheader("💡 Insight Properti")
    st.write(
        "Dapatkan informasi mengenai karakteristik segmen "
        "properti yang sesuai dengan data Anda."
    )


# =========================================================
# AJAKAN ANALISIS
# =========================================================

st.divider()

st.subheader("Mulai Analisis")

st.write(
    "Siap mengetahui segmen properti Anda? "
    "Buka halaman Analisis Properti dan lengkapi seluruh data yang tersedia."
)

st.page_link(
    "pages/1_Analisis_Properti.py",
    label="Mulai Analisis Properti",
    icon="🏠"
)

):
    st.switch_page("pages/1_Analisis_Properti.py")


# =========================================================
# INFORMASI METODE
# =========================================================

st.divider()

with st.expander("Tentang metode analisis"):

    st.write(
        "Aplikasi ini menggunakan metode K-Means untuk mengelompokkan "
        "properti berdasarkan kemiripan karakteristiknya."
    )

    st.write(
        "Model yang digunakan merupakan model yang telah dilatih "
        "sebelumnya. Aplikasi tidak melakukan pelatihan ulang ketika "
        "pengguna melakukan analisis."
    )

