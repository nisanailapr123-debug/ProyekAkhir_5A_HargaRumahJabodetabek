import streamlit as st
import pandas as pd
import joblib
import json


# =========================
# LOAD MODEL
# =========================

@st.cache_resource
def muat_model():
    model = joblib.load("model/model.pkl")
    scaler = joblib.load("model/scaler.pkl")
    fitur = joblib.load("model/fitur.pkl")

    with open("model/segmen.json", encoding="utf-8") as f:
        info = json.load(f)

    return model, scaler, fitur, info


model, scaler, fitur, info = muat_model()


# =========================
# HALAMAN
# =========================

st.title("Analisis Properti Jabodetabek")

st.write(
    "Masukkan karakteristik properti yang ingin dianalisis. "
    "Sistem akan menentukan segmen properti berdasarkan model "
    "K-Means yang telah dibuat."
)


# =========================
# FORM INPUT
# =========================

with st.form("analisis_properti"):

    st.subheader("Informasi Properti")
    st.caption(
        "Lengkapi seluruh karakteristik properti untuk mendapatkan "
        "hasil segmentasi."
    )

    # =========================
    # HARGA PROPERTI
    # =========================

    st.markdown("### Harga Properti")

    nilai = {}

    m = next(
        item for item in info["masukan"]
        if item["kolom"] == "price_in_rp"
    )

    judul = (
        f"{m['label']} ({m['satuan']})"
        if m["satuan"]
        else m["label"]
    )

    nilai["price_in_rp"] = st.number_input(
        judul,
        min_value=float(m["min"]),
        max_value=float(m["maks"]),
        value=float(m["awal"]),
        step=max((m["maks"] - m["min"]) / 100, 0.001),
        format="%.2f",
        help=(
            f"Rentang data pelatihan: "
            f"{m['min']:,.2f} sampai {m['maks']:,.2f}"
        )
    )

    # =========================
    # UKURAN & RUANG
    # =========================

    st.markdown("### Ukuran & Ruang")

    fitur_ukuran = [
        "land_size_m2",
        "building_size_m2",
        "bedrooms",
        "bathrooms",
        "floors",
    ]

    kolom = st.columns(3)

    for i, f in enumerate(fitur_ukuran):

        m = next(
            item for item in info["masukan"]
            if item["kolom"] == f
        )

        judul = (
            f"{m['label']} ({m['satuan']})"
            if m["satuan"]
            else m["label"]
        )

        nilai[f] = kolom[i % 3].number_input(
            judul,
            min_value=float(m["min"]),
            max_value=float(m["maks"]),
            value=float(m["awal"]),
            step=max((m["maks"] - m["min"]) / 100, 0.001),
            format="%.2f",
            help=(
                f"Rentang data pelatihan: "
                f"{m['min']:,.2f} sampai {m['maks']:,.2f}"
            )
        )

    # =========================
    # FASILITAS
    # =========================

    st.markdown("### Fasilitas")

    fitur_fasilitas = [
        "carports",
        "garages",
        "maid_bedrooms",
        "maid_bathrooms",
    ]

    kolom = st.columns(4)

    for i, f in enumerate(fitur_fasilitas):

        m = next(
            item for item in info["masukan"]
            if item["kolom"] == f
        )

        judul = (
            f"{m['label']} ({m['satuan']})"
            if m["satuan"]
            else m["label"]
        )

        nilai[f] = kolom[i].number_input(
            judul,
            min_value=float(m["min"]),
            max_value=float(m["maks"]),
            value=float(m["awal"]),
            step=max((m["maks"] - m["min"]) / 100, 0.001),
            format="%.2f",
            help=(
                f"Rentang data pelatihan: "
                f"{m['min']:,.2f} sampai {m['maks']:,.2f}"
            )
        )

    # =========================
    # INFORMASI TAMBAHAN
    # =========================

    st.markdown("### Informasi Properti")

    kolom = st.columns(2)

    for i, f in enumerate([
        "year_built",
        "long",
    ]):

        m = next(
            item for item in info["masukan"]
            if item["kolom"] == f
        )

        judul = (
            f"{m['label']} ({m['satuan']})"
            if m["satuan"]
            else m["label"]
        )

        nilai[f] = kolom[i].number_input(
            judul,
            min_value=float(m["min"]),
            max_value=float(m["maks"]),
            value=float(m["awal"]),
            step=max((m["maks"] - m["min"]) / 100, 0.001),
            format="%.2f",
            help=(
                f"Rentang data pelatihan: "
                f"{m['min']:,.2f} sampai {m['maks']:,.2f}"
            )
        )

    st.divider()

    analisis = st.form_submit_button(
        "Analisis Properti",
        use_container_width=True
    )


# =========================
# HASIL ANALISIS
# =========================

if analisis:

    X = pd.DataFrame([nilai])[fitur]

    X_skala = scaler.transform(X)

    klaster = int(
        model.predict(X_skala)[0]
    )

    nama_segmen = info["nama_segmen"].get(
        str(klaster),
        f"Segmen {klaster}"
    )

    st.success(
        f"Properti masuk ke **{nama_segmen}**"
    )

    st.subheader("Hasil Analisis")

    st.write(
        f"Berdasarkan karakteristik yang kamu masukkan, "
        f"properti ini termasuk **{nama_segmen}**."
    )
