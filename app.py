from __future__ import annotations

import json

import joblib
import pandas as pd
import streamlit as st


# ============================================================
# KONFIGURASI
# ============================================================

st.set_page_config(
    page_title="Analisis Properti Jabodetabek",
    page_icon="🏠",
    layout="wide",
)


# ============================================================
# LOAD MODEL
# ============================================================

@st.cache_resource
def muat_model():
    model = joblib.load("model/model.pkl")
    scaler = joblib.load("model/scaler.pkl")
    fitur = joblib.load("model/fitur.pkl")

    with open("model/segmen.json", encoding="utf-8") as f:
        info = json.load(f)

    return model, scaler, fitur, info


try:
    model, scaler, fitur, info = muat_model()

except FileNotFoundError:
    st.error(
        "Berkas model belum ditemukan. "
        "Pastikan folder model berisi model.pkl, scaler.pkl, "
        "fitur.pkl, dan segmen.json."
    )
    st.stop()


NAMA = info["nama_segmen"]
PROFIL = pd.DataFrame(info["profil_relatif"])
MASUKAN = {m["kolom"]: m for m in info["masukan"]}

# ============================================================
# HITUNG CICILAN
# ============================================================
def hitung_cicilan(harga_rumah):
    dp = harga_rumah * 0.20
    pinjaman = harga_rumah - dp

    bunga_tahunan = 0.08
    bunga_bulanan = bunga_tahunan / 12
    tenor_bulan = 15 * 12

    cicilan = (
        pinjaman
        * bunga_bulanan
        * (1 + bunga_bulanan) ** tenor_bulan
        / ((1 + bunga_bulanan) ** tenor_bulan - 1)
    )

    return dp, pinjaman, cicilan
    
# ============================================================
# SESSION STATE
# ============================================================

if "halaman" not in st.session_state:
    st.session_state.halaman = "home"

if "hasil_klaster" not in st.session_state:
    st.session_state.hasil_klaster = None

if "nilai_properti" not in st.session_state:
    st.session_state.nilai_properti = None
    
if "hasil_worth" not in st.session_state:
    st.session_state.hasil_worth = None


# ============================================================
# STYLE
# ============================================================

st.markdown(
    """
    <style>
    .stApp {
        background-color: #F8FAFC;
    }

    .hero {
        padding: 50px 20px 35px 20px;
        text-align: center;
    }

    .hero h1 {
        color: #163B65;
        font-size: 42px;
        font-weight: 700;
        margin-bottom: 12px;
    }

    .hero p {
        color: #64748B;
        font-size: 18px;
        max-width: 750px;
        margin: auto;
    }

    .info-card {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 24px;
        min-height: 170px;
    }

    .info-card h3 {
        color: #163B65;
        margin-bottom: 10px;
    }

    .info-card p {
        color: #64748B;
        line-height: 1.6;
    }

    .result-card {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 28px;
        margin: 15px 0;
    }

    .result-title {
        color: #163B65;
        font-size: 30px;
        font-weight: 700;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# HOME
# ============================================================

def halaman_home():

    st.markdown(
        """
        <div class="hero">
            <h1>Analisis Properti Jabodetabek</h1>
            <p>
                Kenali karakteristik properti berdasarkan segmentasi
                K-Means dan temukan posisi properti Anda di antara
                karakteristik rumah pada data Jabodetabek.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
            <div class="info-card">
                <h3>🏠 Analisis Properti</h3>
                <p>
                    Masukkan karakteristik properti seperti harga,
                    luas, jumlah kamar, lantai, dan fasilitas rumah.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
            <div class="info-card">
                <h3>📊 Segmentasi K-Means</h3>
                <p>
                    Sistem menentukan segmen properti berdasarkan
                    kemiripan karakteristik dengan model K-Means.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            """
            <div class="info-card">
                <h3>💡 Insight Properti</h3>
                <p>
                    Lihat karakteristik utama dari segmen properti
                    yang paling sesuai dengan data yang Anda masukkan.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")
    st.write("")

    tengah = st.columns([1, 2, 1])[1]

    with tengah:
        if st.button(
            "🚀 Mulai Analisis Properti",
            use_container_width=True,
        ):
            st.session_state.halaman = "analisis"
            st.rerun()

    st.write("")
    st.divider()

    st.subheader("Tentang Analisis")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            """
            **Metode yang digunakan**

            Sistem menggunakan **K-Means Clustering** untuk
            mengelompokkan properti berdasarkan karakteristik
            yang digunakan pada model.
            """
        )

    with col2:
        st.markdown(
            f"""
            **Informasi model**

            - Jumlah segmen: **{info["k"]}**
            - Jumlah fitur: **{len(fitur)}**
            - Silhouette Score: **{info["silhouette"]:.3f}**
            """
        )


# ============================================================
# ANALISIS PROPERTI
# ============================================================

def halaman_analisis():

    st.title("Analisis Properti")

    st.write(
        "Masukkan seluruh karakteristik properti untuk mengetahui "
        "segmen yang paling sesuai berdasarkan model K-Means."
    )

    st.divider()

    nilai = {}

    # --------------------------------------------------------
    # HARGA
    # --------------------------------------------------------

    st.subheader("💰 Harga Properti")

    harga = st.columns(1)
    
    with harga[0]:
        f = "price_in_rp"
    
        if f in MASUKAN:
            m = MASUKAN[f]
    
            nilai[f] = st.number_input(
                "Harga Properti (Rp)",
                min_value=float(m["min"]),
                max_value=float(m["maks"]),
                value=float(m["awal"]),
                step=10000000.0,
                format="%.0f",
                help=(
                    f"Masukkan harga properti dalam Rupiah. "
                    f"Rentang data pelatihan: "
                    f"Rp{m['min']:,.0f} - Rp{m['maks']:,.0f}"
                ),
            )
    # --------------------------------------------------------
    # UKURAN DAN RUANG
    # --------------------------------------------------------


        st.subheader("📐 Ukuran & Ruang")
        
        fitur_ruang = [
            "land_size_m2",
            "building_size_m2",
            "bedrooms",
            "bathrooms",
            "floors",
        ]
        
        kolom = st.columns(2)
        
        for i, f in enumerate(fitur_ruang):
        
            if f not in MASUKAN:
                continue
        
            m = MASUKAN[f]
        
            judul = (
                f"{m['label']} ({m['satuan']})"
                if m["satuan"]
                else m["label"]
            )
        
            with kolom[i % 2]:
        
                # Jumlah kamar tidur, kamar mandi, dan lantai
                # menggunakan bilangan bulat.
                if f in ["bedrooms", "bathrooms", "floors"]:
        
                    nilai[f] = st.number_input(
                        judul,
                        min_value=int(m["min"]),
                        max_value=int(m["maks"]),
                        value=int(m["awal"]),
                        step=1,
                        format="%d",
                        help=(
                            f"Rentang data pelatihan: "
                            f"{m['min']:,.0f} - {m['maks']:,.0f}"
                        ),
                    )
        
                else:
        
                    nilai[f] = st.number_input(
                        judul,
                        min_value=float(m["min"]),
                        max_value=float(m["maks"]),
                        value=float(m["awal"]),
                        step=max(
                            (float(m["maks"]) - float(m["min"])) / 100,
                            0.001
                        ),
                        format="%.2f",
                        help=(
                            f"Rentang data pelatihan: "
                            f"{m['min']:,.2f} - {m['maks']:,.2f}"
                        ),
                    )


    # --------------------------------------------------------
    # FASILITAS
    # --------------------------------------------------------

        st.subheader("🚗 Fasilitas")
        
        fitur_fasilitas = [
            "carports",
            "garages",
            "maid_bedrooms",
            "maid_bathrooms",
        ]
        
        kolom = st.columns(2)
        
        for i, f in enumerate(fitur_fasilitas):
        
            if f not in MASUKAN:
                continue
        
            m = MASUKAN[f]
        
            judul = (
                f"{m['label']} ({m['satuan']})"
                if m["satuan"]
                else m["label"]
            )
        
            with kolom[i % 2]:
        
                # Semua fitur jumlah menggunakan bilangan bulat
                if f in [
                    "carports",
                    "garages",
                    "maid_bedrooms",
                    "maid_bathrooms",
                ]:
        
                    nilai[f] = st.number_input(
                        judul,
                        min_value=int(m["min"]),
                        max_value=int(m["maks"]),
                        value=int(m["awal"]),
                        step=1,
                        format="%d",
                        help=(
                            f"Rentang data pelatihan: "
                            f"{m['min']:,.0f} - {m['maks']:,.0f}"
                        ),
                    )
        
                else:
        
                    nilai[f] = st.number_input(
                        judul,
                        min_value=float(m["min"]),
                        max_value=float(m["maks"]),
                        value=float(m["awal"]),
                        step=max(
                            (float(m["maks"]) - float(m["min"])) / 100,
                            0.001
                        ),
                        format="%.2f",
                        help=(
                            f"Rentang data pelatihan: "
                            f"{m['min']:,.2f} - {m['maks']:,.2f}"
                        ),
                    )

    # --------------------------------------------------------
    # INFORMASI PROPERTI
    # --------------------------------------------------------

    st.subheader("🏡 Informasi Properti")

    fitur_info = [
        "year_built",
        "long",
    ]

    kolom = st.columns(2)
    
    for i, f in enumerate(fitur_info):
        if f not in MASUKAN:
        continue

    m = MASUKAN[f]

    judul = (
        f"{m['label']} ({m['satuan']})"
        if m["satuan"]
        else m["label"]
    )

    with kolom[i % 2]:

        # ----------------------------------------------------
        # TAHUN PEMBANGUNAN
        # ----------------------------------------------------
        
    if f == "year_built":

            tahun_min = int(m["min"])
            tahun_maks = int(m["maks"])
            tahun_awal = int(m["awal"])

            pilihan_tahun = list(
                range(
                    tahun_maks,
                    tahun_min - 1,
                    -1
                )
            )

            nilai[f] = st.selectbox(
                "Tahun Pembangunan",
                options=pilihan_tahun,
                index=(
                    pilihan_tahun.index(tahun_awal)
                    if tahun_awal in pilihan_tahun
                    else 0
                ),
                help=(
                    f"Rentang data pelatihan: "
                    f"{tahun_min} - {tahun_maks}"
                ),
            )

        # ----------------------------------------------------
        # FITUR LAIN
        # ----------------------------------------------------

        else:

            nilai[f] = st.number_input(
                judul,
                min_value=float(m["min"]),
                max_value=float(m["maks"]),
                value=float(m["awal"]),
                step=max(
                    (
                        float(m["maks"])
                        - float(m["min"])
                    ) / 100,
                    0.001
                ),
                format="%.2f",
                help=(
                    f"Rentang data pelatihan: "
                    f"{m['min']:,.2f} - "
                    f"{m['maks']:,.2f}"
                ),
            )

st.write("")
st.divider()

    kolom_tombol = st.columns([1, 2, 1])

    with kolom_tombol[1]:

        analisis = st.button(
            "🔍 Analisis Properti",
            use_container_width=True,
        )

    if analisis:

        # Pastikan seluruh fitur model tersedia
        fitur_belum_ada = [
            f for f in fitur
            if f not in nilai
        ]

        if fitur_belum_ada:
            st.error(
                "Masih ada fitur model yang belum diisi: "
                + ", ".join(fitur_belum_ada)
            )
            return

        # ----------------------------------------------------
        # PREDIKSI
        # ----------------------------------------------------

        X = pd.DataFrame([nilai])[fitur]

        X_skala = scaler.transform(X)

        klaster = int(model.predict(X_skala)[0])

        # Simpan hasil
        st.session_state.hasil_klaster = klaster
        st.session_state.nilai_properti = nilai

        st.session_state.halaman = "hasil"

        st.rerun()


# ============================================================
# HASIL SEGMENTASI
# ============================================================

def halaman_hasil():

    klaster = st.session_state.hasil_klaster

    if klaster is None:
        st.session_state.halaman = "analisis"
        st.rerun()

    nama_segmen = NAMA[str(klaster)]

    st.title("Hasil Analisis Properti")

    st.write(
        "Berdasarkan karakteristik properti yang Anda masukkan, "
        "model K-Means menempatkan properti Anda pada segmen berikut."
    )

    st.write("")

    st.markdown(
        f"""
        <div class="result-card">
            <div class="result-title">
                Segmen {klaster}
            </div>
            <h2>{nama_segmen}</h2>
            <p>
                Properti Anda memiliki karakteristik yang paling
                mendekati profil segmen ini berdasarkan model K-Means.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    kiri, kanan = st.columns(2)

    # --------------------------------------------------------
    # CIRI KHAS
    # --------------------------------------------------------

    with kiri:

        st.subheader("📊 Ciri Khas Segmen")

        st.caption(
            "Nilai menunjukkan posisi relatif karakteristik segmen "
            "terhadap rata-rata seluruh data."
        )

        ciri = (
            PROFIL[str(klaster)]
            .sort_values(key=abs, ascending=False)
            .head(6)
        )

        tabel_ciri = pd.DataFrame(
            {
                "Ciri": [
                    MASUKAN[f]["label"]
                    for f in ciri.index
                ],
                "Simpangan": ciri.to_numpy().round(2),
                "Arah": [
                    "Di atas rata-rata" if v > 0
                    else "Di bawah rata-rata"
                    for v in ciri
                ],
            }
        )

        st.dataframe(
            tabel_ciri,
            hide_index=True,
            use_container_width=True,
        )

    # --------------------------------------------------------
    # DATA PROPERTI USER
    # --------------------------------------------------------

    with kanan:

        st.subheader("🏠 Data Properti Anda")

        nilai = st.session_state.nilai_properti

        data_user = []

        for f in fitur:

            m = MASUKAN[f]

            data_user.append(
                {
                    "Fitur": m["label"],
                    "Nilai": nilai[f],
                }
            )

        st.dataframe(
            pd.DataFrame(data_user),
            hide_index=True,
            use_container_width=True,
        )

    st.write("")
    st.divider()

    # --------------------------------------------------------
    # INFORMASI SEGMEN
    # --------------------------------------------------------

    st.subheader("📌 Posisi Segmen dalam Data")

    jml = info["jumlah_anggota"][str(klaster)]

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Jumlah Properti",
            f"{jml:,}",
        )

    with col2:
        persentase = jml / info["jumlah_baris"] * 100

        st.metric(
            "Proporsi Data",
            f"{persentase:.1f}%",
        )

    with col3:
        st.metric(
            "Jumlah Segmen",
            info["k"],
        )

    st.write("")
    if st.button("💡 Cek Worth to Buy", use_container_width=True):
        st.session_state.halaman = "worth"
        st.rerun()
    if st.button("🔄 Analisis Properti Lain"):
        st.session_state.hasil_klaster = None
        st.session_state.nilai_properti = None
        st.session_state.halaman = "analisis"
        st.rerun()
        
# ============================================================
# WORTH TO BUY
# ============================================================

def halaman_worth():

    st.title("Cek Worth to Buy")

    st.write(
        "Masukkan kondisi keuangan Anda untuk melihat "
        "kemampuan finansial terhadap properti yang dianalisis."
    )

    st.divider()

    # --------------------------------------------------------
    # DATA PROPERTI
    # --------------------------------------------------------

    if st.session_state.nilai_properti is None:
        st.warning(
            "Data properti belum tersedia. "
            "Silakan lakukan analisis properti terlebih dahulu."
        )
        return

    harga_rumah = float(
        st.session_state.nilai_properti["price_in_rp"]
    )

    # --------------------------------------------------------
    # SIMULASI KPR
    # --------------------------------------------------------

    dp = harga_rumah * 0.20
    pinjaman = harga_rumah * 0.80

    bunga_tahunan = 0.08
    bunga_bulanan = bunga_tahunan / 12
    tenor_bulan = 15 * 12

    cicilan = (
        pinjaman
        * bunga_bulanan
        * (1 + bunga_bulanan) ** tenor_bulan
        / (
            (1 + bunga_bulanan) ** tenor_bulan - 1
        )
    )

    st.subheader("🏠 Simulasi Properti")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Harga Properti",
            f"Rp{harga_rumah:,.0f}"
        )

    with col2:
        st.metric(
            "DP 20%",
            f"Rp{dp:,.0f}"
        )

    with col3:
        st.metric(
            "Estimasi Cicilan",
            f"Rp{cicilan:,.0f}/bulan"
        )

    st.caption(
        "Simulasi: DP 20% • Bunga 8% per tahun • "
        "Tenor 15 tahun"
    )

    st.divider()

    # --------------------------------------------------------
    # KONDISI KEUANGAN
    # --------------------------------------------------------

    st.subheader("💰 Kondisi Keuangan")

    col1, col2 = st.columns(2)

    with col1:

        penghasilan = st.number_input(
            "Penghasilan Bulanan (Rp)",
            min_value=0.0,
            value=0.0,
            step=100000.0,
            format="%.0f",
        )

        pengeluaran = st.number_input(
            "Pengeluaran Bulanan (Rp)",
            min_value=0.0,
            value=0.0,
            step=100000.0,
            format="%.0f",
        )

    with col2:

        tabungan = st.number_input(
            "Tabungan (Rp)",
            min_value=0.0,
            value=0.0,
            step=100000.0,
            format="%.0f",
        )

        tanggungan = st.number_input(
            "Jumlah Tanggungan Keluarga",
            min_value=0,
            value=0,
            step=1,
            format="%d",
        )

    st.write("")

    # --------------------------------------------------------
    # HITUNG WORTH TO BUY
    # --------------------------------------------------------

    if st.button(
        "💡 Cek Worth to Buy",
        use_container_width=True,
    ):

        if penghasilan <= 0:
            st.error(
                "Penghasilan bulanan harus lebih dari Rp0."
            )
            return

        if pengeluaran > penghasilan:
            st.error(
                "Pengeluaran bulanan tidak boleh lebih besar "
                "dari penghasilan."
            )
            return

        # ====================================================
        # 1. KEMAMPUAN MEMBAYAR CICILAN — BOBOT 40%
        # ====================================================

        sisa_penghasilan = penghasilan - pengeluaran

        if sisa_penghasilan <= 0:
            rasio_cicilan = 1
        else:
            rasio_cicilan = cicilan / sisa_penghasilan

        if rasio_cicilan <= 0.30:
            skor_cicilan = 100
        elif rasio_cicilan <= 0.40:
            skor_cicilan = 85
        elif rasio_cicilan <= 0.50:
            skor_cicilan = 70
        elif rasio_cicilan <= 0.60:
            skor_cicilan = 50
        else:
            skor_cicilan = 25

        # ====================================================
        # 2. RASIO PENGELUARAN — BOBOT 25%
        # ====================================================

        rasio_pengeluaran = (
            pengeluaran / penghasilan
        )

        if rasio_pengeluaran <= 0.30:
            skor_pengeluaran = 100
        elif rasio_pengeluaran <= 0.40:
            skor_pengeluaran = 90
        elif rasio_pengeluaran <= 0.50:
            skor_pengeluaran = 75
        elif rasio_pengeluaran <= 0.60:
            skor_pengeluaran = 50
        else:
            skor_pengeluaran = 25

        # ====================================================
        # 3. KESIAPAN TABUNGAN — BOBOT 25%
        # ====================================================

        rasio_tabungan = (
            tabungan / dp
            if dp > 0
            else 0
        )

        if rasio_tabungan >= 1.00:
            skor_tabungan = 100
        elif rasio_tabungan >= 0.75:
            skor_tabungan = 85
        elif rasio_tabungan >= 0.50:
            skor_tabungan = 70
        elif rasio_tabungan >= 0.25:
            skor_tabungan = 50
        else:
            skor_tabungan = 25

        # ====================================================
        # 4. TANGGUNGAN KELUARGA — BOBOT 10%
        # ====================================================

        if tanggungan <= 1:
            skor_tanggungan = 100
        elif tanggungan <= 3:
            skor_tanggungan = 75
        elif tanggungan <= 5:
            skor_tanggungan = 50
        else:
            skor_tanggungan = 25

        # ====================================================
        # TOTAL SKOR
        # ====================================================

        skor_akhir = (
            (skor_cicilan * 0.40)
            + (skor_pengeluaran * 0.25)
            + (skor_tabungan * 0.25)
            + (skor_tanggungan * 0.10)
        )

        # ====================================================
        # REKOMENDASI
        # ====================================================

        if skor_akhir >= 75:
            rekomendasi = "Worth to Buy"
        elif skor_akhir >= 50:
            rekomendasi = "Consider"
        else:
            rekomendasi = "Not Recommended"

        # ====================================================
        # SIMPAN HASIL
        # ====================================================

        st.session_state.data_finansial = {
            "penghasilan": penghasilan,
            "pengeluaran": pengeluaran,
            "tabungan": tabungan,
            "tanggungan": tanggungan,
        }

        st.session_state.hasil_worth = {
            "harga": harga_rumah,
            "dp": dp,
            "pinjaman": pinjaman,
            "cicilan": cicilan,
            "skor_cicilan": skor_cicilan,
            "skor_pengeluaran": skor_pengeluaran,
            "skor_tabungan": skor_tabungan,
            "skor_tanggungan": skor_tanggungan,
            "skor_akhir": skor_akhir,
            "rekomendasi": rekomendasi,
        }

        st.session_state.halaman = "hasil_worth"
        st.rerun()

# ============================================================
# HASIL WORTH TO BUY
# ============================================================
def halaman_hasil_worth():

    st.title("Hasil Worth to Buy")

    hasil = st.session_state.hasil_worth

    if hasil is None:
        st.warning(
            "Hasil Worth to Buy belum tersedia. "
            "Silakan lakukan pengecekan terlebih dahulu."
        )

        if st.button(
            "💡 Kembali ke Worth to Buy",
            use_container_width=True,
        ):
            st.session_state.halaman = "worth"
            st.rerun()

        return

    # --------------------------------------------------------
    # DATA HASIL
    # --------------------------------------------------------

    rekomendasi = hasil["rekomendasi"]
    skor_akhir = hasil["skor_akhir"]

    harga = hasil["harga"]
    dp = hasil["dp"]
    cicilan = hasil["cicilan"]

    # --------------------------------------------------------
    # HASIL UTAMA
    # --------------------------------------------------------

    if rekomendasi == "Worth to Buy":
        st.success(
            f"## 🟢 {rekomendasi}\n\n"
            f"Properti ini secara simulasi memiliki "
            f"kemampuan finansial yang relatif baik "
            f"untuk dipertimbangkan."
        )

    elif rekomendasi == "Consider":
        st.warning(
            f"## 🟡 {rekomendasi}\n\n"
            f"Properti ini masih dapat dipertimbangkan, "
            f"tetapi terdapat beberapa aspek keuangan "
            f"yang perlu diperhatikan."
        )

    else:
        st.error(
            f"## 🔴 {rekomendasi}\n\n"
            f"Berdasarkan simulasi, kondisi finansial "
            f"saat ini belum cukup mendukung pembelian "
            f"properti tersebut."
        )

    st.write("")

    # --------------------------------------------------------
    # SKOR
    # --------------------------------------------------------

    st.subheader("📊 Skor Finansial")

    st.metric(
        "Skor Akhir",
        f"{skor_akhir:.1f} / 100"
    )

    st.progress(
        min(max(skor_akhir / 100, 0.0), 1.0)
    )

    st.divider()

    # --------------------------------------------------------
    # RINGKASAN PROPERTI
    # --------------------------------------------------------

    st.subheader("🏠 Ringkasan Properti")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Harga Properti",
            f"Rp{harga:,.0f}"
        )

    with col2:
        st.metric(
            "DP 20%",
            f"Rp{dp:,.0f}"
        )

    with col3:
        st.metric(
            "Cicilan / Bulan",
            f"Rp{cicilan:,.0f}"
        )

    st.divider()

    # --------------------------------------------------------
    # DETAIL PENILAIAN
    # --------------------------------------------------------

    st.subheader("📋 Detail Penilaian")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Kemampuan Membayar Cicilan — 40%**")
        st.write(
            f"Skor: **{hasil['skor_cicilan']}/100**"
        )

        st.progress(
            hasil["skor_cicilan"] / 100
        )

        st.markdown("**Rasio Pengeluaran — 25%**")
        st.write(
            f"Skor: **{hasil['skor_pengeluaran']}/100**"
        )

        st.progress(
            hasil["skor_pengeluaran"] / 100
        )

    with col2:

        st.markdown("**Kesiapan Tabungan — 25%**")
        st.write(
            f"Skor: **{hasil['skor_tabungan']}/100**"
        )

        st.progress(
            hasil["skor_tabungan"] / 100
        )

        st.markdown("**Tanggungan Keluarga — 10%**")
        st.write(
            f"Skor: **{hasil['skor_tanggungan']}/100**"
        )

        st.progress(
            hasil["skor_tanggungan"] / 100
        )

    st.divider()

    # --------------------------------------------------------
    # INFORMASI
    # --------------------------------------------------------

    st.subheader("💡 Interpretasi")

    if rekomendasi == "Worth to Buy":

        st.write(
            "Skor menunjukkan bahwa kondisi finansial "
            "Anda relatif mendukung pembelian properti "
            "berdasarkan parameter simulasi yang digunakan."
        )

    elif rekomendasi == "Consider":

        st.write(
            "Skor menunjukkan bahwa properti masih dapat "
            "dipertimbangkan, tetapi sebaiknya perhatikan "
            "kembali kemampuan membayar cicilan, "
            "pengeluaran, dan kesiapan tabungan."
        )

    else:

        st.write(
            "Skor menunjukkan bahwa kondisi finansial "
            "belum cukup mendukung pembelian properti "
            "berdasarkan parameter simulasi yang digunakan."
        )

    # --------------------------------------------------------
    # DISCLAIMER
    # --------------------------------------------------------

    st.info(
        "ℹ️ **Catatan:** Hasil ini merupakan simulasi "
        "akademik berdasarkan parameter yang digunakan "
        "dalam proyek. Hasil bukan merupakan keputusan "
        "kredit maupun nasihat keuangan."
    )

    st.divider()

    # --------------------------------------------------------
    # NAVIGASI
    # --------------------------------------------------------

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "🔄 Hitung Ulang",
            use_container_width=True,
        ):
            st.session_state.halaman = "worth"
            st.rerun()

    with col2:
        if st.button(
            "🏠 Analisis Properti Lain",
            use_container_width=True,
        ):
            st.session_state.hasil_klaster = None
            st.session_state.nilai_properti = None
            st.session_state.hasil_worth = None
            st.session_state.data_finansial = None
            st.session_state.halaman = "analisis"
            st.rerun()
# ============================================================
# NAVIGASI SEDERHANA
# ============================================================

if st.session_state.halaman == "home":

    halaman_home()

elif st.session_state.halaman == "analisis":

    halaman_analisis()

elif st.session_state.halaman == "hasil":

    halaman_hasil()

elif st.session_state.halaman == "worth":

    halaman_worth()

elif st.session_state.halaman == "hasil_worth":

    halaman_hasil_worth()
