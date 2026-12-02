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

    st.subheader("Data Properti")

    nilai = {}

    kolom = st.columns(3)

    for i, f in enumerate(fitur):

        m = next(
            item for item in info["masukan"]
            if item["kolom"] == f
        )

        judul = (
            f"{m['label']} ({m['satuan']})"
            if m["satuan"]
            else m["label"]
        )

        langkah = max(
            (m["maks"] - m["min"]) / 100,
            0.001
        )

        nilai[f] = kolom[i % 3].number_input(
            judul,
            min_value=float(m["min"]),
            max_value=float(m["maks"]),
            value=float(m["awal"]),
            step=float(langkah),
            format="%.2f",
            help=(
                f"Rentang pada data pelatihan: "
                f"{m['min']:,.2f} sampai {m['maks']:,.2f}"
            )
        )

    analisis = st.form_submit_button(
        "Analisis Properti"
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
