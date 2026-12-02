## Perbandingan Tiga Kriteria Penentuan k

Ketiga varian memakai himpunan fitur dan penskalaan yang sama, sehingga yang dibandingkan benar-benar kriteria pemilihan k.

| Varian   | Dikerjakan   | Kriteria             | Cara memilih             |   k terpilih |   Silhouette |   Davies-Bouldin |   Inertia |
|:---------|:-------------|:---------------------|:-------------------------|-------------:|-------------:|-----------------:|----------:|
| Varian 1 | Anggota 1    | Metode Elbow         | titik siku kurva inertia |            5 |       0.1469 |           1.8656 |   25984.6 |
| Varian 2 | Anggota 2    | Silhouette Score     | nilai tertinggi          |            2 |       0.3144 |           1.3931 |   34011.8 |
| Varian 3 | Anggota 3    | Davies-Bouldin Index | nilai terendah           |            2 |       0.3144 |           1.3931 |   34011.8 |

**k yang dipakai untuk model final: 2** (2 dari 3 kriteria menunjuk k ini).

> Kolom Inertia tidak dibandingkan antarbaris dengan k berbeda, karena inertia selalu turun ketika k bertambah.
