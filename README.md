# Analisis Properti Rumah Jabodetabek Menggunakan K-Means Clustering

Proyek Akhir Pembelajaran Mesin (INF62325) — Informatika 5A  
Universitas Islam Negeri Siber Syekh Nurjati Cirebon

## 1. Informasi Proyek

**Nama proyek:** Harga Rumah JABODETABEK

**Metode:** K-Means Clustering (Unsupervised Learning)

Proyek ini bertujuan mengelompokkan properti rumah di wilayah Jabodetabek berdasarkan harga dan karakteristiknya. Tahapan penelitian meliputi Exploratory Data Analysis (EDA), preprocessing, perbandingan kriteria penentuan jumlah klaster, pemilihan fitur, pelatihan model final, serta pengembangan aplikasi web menggunakan Streamlit.

Aplikasi menerima karakteristik satu properti dan memberikan hasil pengelompokan berupa nama segmen, profil segmen, serta saran tindakan yang dapat digunakan sebagai referensi dalam memahami karakteristik properti.

## 2. Anggota Kelompok

| No. | Nama Anggota | NIM | Pembagian Varian |
|---|---|---|---|
| 1 | Nisa Naila | 2488010024 | Elbow |
| 2 | Najwa Ramadhan | 2488010001 | Silhouette Score |
| 3 | Haikal Azkal Azkiya | 2488010038 | Davies-Bouldin Index |

Penyiapan data, perbandingan varian, pemilihan fitur, model final, dan aplikasi web dikerjakan bersama kelompok.

## 3. Tools dan Library

- **Python** — bahasa pemrograman.
- **Google Colab** — eksplorasi data, eksperimen, dan pelatihan model.
- **GitHub** — pengelolaan repositori dan dokumentasi proyek.
- **pandas dan NumPy** — pengolahan data dan operasi numerik.
- **Matplotlib** — visualisasi data dan hasil eksperimen.
- **scikit-learn (1.6.1)** — StandardScaler, K-Means, dan evaluasi klaster.
- **joblib** — penyimpanan dan pemuatan artefak model.
- **Streamlit** — pengembangan antarmuka aplikasi web.

## 4. Dataset dan Preprocessing

| Keterangan | Informasi |
|---|---|
| Sumber data | Listing properti Rumah123, tersedia melalui Kaggle |
| Wilayah | Jakarta, Bogor, Depok, Tangerang, dan Bekasi |
| Dataset | [Jabodetabek House Price](https://www.kaggle.com/datasets/nafisbarizki/daftar-harga-rumah-jabodetabek) |
| Jumlah data bersih yang digunakan | 3.553 baris |
| Jumlah fitur numerik awal | 14 |
| Jumlah fitur final | 12 |

### A. Exploratory Data Analysis (EDA)

EDA mencakup pemeriksaan struktur data, tipe data, nilai hilang, duplikasi, distribusi fitur numerik, perbedaan skala, pencilan, dan korelasi antarfitur.

### B. Data Preprocessing

Alur preprocessing mengikuti cabang klastering K-Means: pemeriksaan dan penghapusan duplikasi jika ditemukan, pemisahan identitas, pemilihan kolom numerik, imputasi median untuk nilai hilang, serta pembatasan pencilan menggunakan IQR. Dataset bersih disimpan dalam `data_bersih.csv` dan digunakan bersama oleh ketiga varian.

Pada proyek klastering ini tidak dilakukan pembagian data training dan testing karena tidak terdapat label target. Standardisasi dilakukan saat setiap varian dilatih dan saat pelatihan model final menggunakan `StandardScaler`. Scaler final disimpan dan digunakan kembali pada aplikasi dengan `transform()`, bukan `fit_transform()`. Ketiga varian menggunakan data, fitur, dan pengaturan pelatihan yang sama, sehingga perbandingan berfokus pada kriteria pemilihan jumlah klaster.

## 5. Eksperimen dan Penentuan Jumlah Klaster

Pengujian dilakukan pada rentang k = 2 hingga k = 10 dengan `random_state=42` dan `n_init=20`.

| Varian | Kriteria | k terpilih | Silhouette | Davies-Bouldin | Inertia |
|---|---|---:|---:|---:|---:|
| 1 | Elbow | 5 | 0,1469 | 1,8656 | 25.984,56 |
| 2 | Silhouette Score | 2 | 0,3144 | 1,3931 | 34.011,79 |
| 3 | Davies-Bouldin Index | 2 | 0,3144 | 1,3931 | 34.011,79 |

Kelompok menetapkan **k = 2** karena dua dari tiga kriteria memberikan hasil yang sama. Calinski-Harabasz Index juga mendukung k = 2 dengan nilai 1.642,3124.

Elbow memilih titik siku berdasarkan perubahan inertia, sedangkan Silhouette dan Davies-Bouldin mempertimbangkan kekompakan serta pemisahan klaster. Inertia tidak dibandingkan secara langsung untuk menentukan pilihan antara jumlah klaster yang berbeda.

## 6. Pemilihan Fitur Final

Dua himpunan fitur dibandingkan menggunakan k = 2.

| Metrik | Himpunan A | Himpunan B |
|---|---:|---:|
| Jumlah fitur | 14 | 12 |
| Silhouette Score | 0,3144 | **0,3458** |
| Davies-Bouldin Index | 1,3931 | **1,2730** |

**Himpunan B dipilih** karena menghasilkan Silhouette yang lebih tinggi dan Davies-Bouldin yang lebih rendah. Fitur `building_age` dihilangkan karena berkorelasi sangat tinggi dengan `year_built`, sedangkan `lat` dihilangkan karena kurang membedakan kedua klaster.

Urutan 12 fitur final:

| No. | Fitur | Keterangan | Satuan |
|---|---|---|---|
| 1 | `price_in_rp` | Harga rumah | Rupiah |
| 2 | `long` | Koordinat bujur | Derajat |
| 3 | `bedrooms` | Jumlah kamar tidur | Ruangan |
| 4 | `bathrooms` | Jumlah kamar mandi | Ruangan |
| 5 | `land_size_m2` | Luas tanah | m² |
| 6 | `building_size_m2` | Luas bangunan | m² |
| 7 | `carports` | Kapasitas carport | Mobil |
| 8 | `maid_bedrooms` | Jumlah kamar tidur ART | Ruangan |
| 9 | `maid_bathrooms` | Jumlah kamar mandi ART | Ruangan |
| 10 | `floors` | Jumlah lantai | Lantai |
| 11 | `year_built` | Tahun pembangunan | Tahun |
| 12 | `garages` | Kapasitas garasi | Mobil |

## 7. Hasil Model Final dan Interpretasi Segmen

| Parameter | Hasil |
|---|---:|
| Jumlah data | 3.553 |
| Jumlah klaster | 2 |
| Jumlah fitur | 12 |
| Silhouette Score | 0,3458 |
| Davies-Bouldin Index | 1,2730 |
| Rata-rata Adjusted Rand Index (ARI) | 0,999 |
| Kecocokan muat ulang model (300 baris) | 100% |
| Kecocokan inferensi aplikasi dan notebook (3.553 baris) | 100% |
| Pemeriksaan otomatis sebelum publikasi | 21 lulus, 0 gagal, 0 perlu diperiksa |

### Profil Segmen

| Klaster | Nama segmen | Jumlah | Persentase | Karakteristik |
|---|---|---:|---:|---|
| 0 | Properti Ekonomis-Menengah | 2.410 | 67,8% | Harga dan luas bangunan relatif lebih rendah, dengan ukuran rumah dan jumlah ruangan yang cenderung lebih kecil. |
| 1 | Properti Premium | 1.143 | 32,2% | Harga dan luas bangunan relatif lebih tinggi, dengan ukuran rumah dan jumlah ruangan yang cenderung lebih besar. |

**Saran tindakan:**

- Properti Ekonomis-Menengah: bandingkan harga, luas bangunan, dan fasilitas sesuai kebutuhan serta anggaran yang tersedia.
- Properti Premium: pertimbangkan kebutuhan ruang, fasilitas, dan kesesuaian harga dengan anggaran yang lebih besar.

### Keterbatasan Model

Silhouette Score sebesar 0,3458 menunjukkan pemisahan klaster masih relatif lemah meskipun dapat dipertanggungjawabkan. ARI yang mendekati 1 menunjukkan hasil pengelompokan stabil terhadap perubahan seed, bukan berarti pemisahan klaster sempurna. Kecocokan inferensi 100% merupakan ukuran konsistensi hasil program, bukan akurasi terhadap label sebenarnya.

Nama segmen bersifat relatif terhadap dataset penelitian dan bukan kategori harga resmi pasar properti. Model tidak memprediksi harga rumah atau menentukan kelayakan investasi. Penggunaan dua klaster menyederhanakan interpretasi, tetapi tidak menggambarkan seluruh variasi properti di Jabodetabek secara terperinci.

## 8. Aplikasi Web dan Cara Menjalankan

**URL aplikasi Streamlit:** [Buka Aplikasi Klastering Properti Jabodetabek](https://klastering-rumah-jabodetabek.streamlit.app/))

Aplikasi menerima masukan satu properti berdasarkan 12 fitur final, menggunakan scaler dan model yang telah disimpan, lalu menampilkan nama segmen, karakteristik, dan saran tindakan tanpa melakukan pelatihan ulang.

### Menjalankan melalui Streamlit Community Cloud

1. Buka URL aplikasi yang dicantumkan setelah publikasi.
2. Masukkan karakteristik properti sesuai label dan satuan.
3. Klik tombol analisis.
4. Baca hasil segmen dan saran tindakan.

### Menjalankan secara lokal

1. Clone atau unduh repositori ini.
2. Buka terminal di akar repositori yang berisi `app.py`.
3. Instal dependensi dan jalankan aplikasi:

```bash
pip install -r requirements.txt
streamlit run app.py
```

4. Buka `http://localhost:8501` melalui browser.

Gunakan Python 3.12 sesuai panduan proyek dan pastikan versi scikit-learn sama dengan versi saat pelatihan, yaitu 1.6.1.

### Menjalankan eksperimen melalui Google Colab

Buka notebook pada folder Pertemuan 12, 13, dan 14 secara berurutan. Hubungkan Google Drive kelompok, sesuaikan lokasi folder kerja jika diperlukan, lalu jalankan sel sesuai petunjuk notebook.

## 9. Struktur dan Luaran Proyek

Repositori disusun berdasarkan tahapan pertemuan, dengan artefak aplikasi pada akar repositori.

| Lokasi | Isi |
|---|---|
| `Pertemuan_12_Penyiapan_Data/` | Notebook penyiapan data dan dataset |
| `Pertemuan_13_Varian_Opsi_B/` | Notebook tiga varian, JSON eksperimen, dan perbandingan kelompok |
| `Pertemuan_14_Aplikasi_Web/` | Notebook pelatihan model final dan aplikasi web |
| `data/` | Dataset dan hasil perbandingan serta pengujian model |
| `gambar/` | Visualisasi EDA dan hasil eksperimen |
| `Laporan/` | Dokumen proyek |
| `model/model.pkl` | Model K-Means terlatih |
| `model/scaler.pkl` | StandardScaler terlatih |
| `model/fitur.pkl` | Daftar fitur final sesuai urutan pelatihan |
| `model/segmen.json` | Nama, profil, label, satuan, dan saran tindakan segmen |
| `alat.py` | Modul fungsi bersama |
| `app.py` | Program aplikasi Streamlit |
| `requirements.txt` | Daftar dependensi aplikasi |

## 10. Kesimpulan

Implementasi K-Means pada 3.553 data properti menghasilkan dua segmen dengan 12 fitur final, yaitu Properti Ekonomis-Menengah dan Properti Premium. Pemilihan fitur meningkatkan kualitas pemisahan klaster berdasarkan Silhouette Score dan Davies-Bouldin Index. Model juga menunjukkan stabilitas tinggi serta konsistensi inferensi antara notebook dan aplikasi. Aplikasi Streamlit dikembangkan agar hasil pengelompokan dapat digunakan oleh pengguna tanpa melakukan pelatihan model ulang.
