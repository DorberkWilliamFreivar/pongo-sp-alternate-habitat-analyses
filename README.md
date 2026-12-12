# WaldRaum: Pemetaan Habitat Alternatif *Pongo* sp.

> Menjaga hutan dimulai dari mengenali spesiesnya.

WaldRaum (bahasa Jerman untuk "ruang hutan") adalah proyek *data wrangling* dan *machine learning* untuk memetakan kandidat habitat alternatif tiga spesies orangutan Indonesia yang berstatus *Critically Endangered*:

| Spesies | Nama umum |
|---|---|
| *Pongo abelii* | Orangutan Sumatera |
| *Pongo tapanuliensis* | Orangutan Tapanuli |
| *Pongo pygmaeus* | Orangutan Kalimantan |

> [!WARNING]
> Fitur prediksi bergantung pada Open-Meteo API dan dibatasi **80 prediksi per hari per perangkat** serta **40 request per jam**. Lihat [Menjalankan web app](#2-menjalankan-web-app).

Enam sumber data dengan format berbeda (SHP, TIF, API JSON, dan TXT) disatukan ke dalam 4.503 grid berukuran 25 × 25 km di seluruh Indonesia. Hasilnya dipakai untuk melatih model klasifikasi yang memperkirakan apakah suatu koordinat memiliki kondisi lingkungan yang mirip dengan habitat *Pongo* sp., baik di dalam maupun di luar pulau sebaran aslinya. Hasil akhirnya disajikan dalam web app Streamlit.

Proyek ini adalah Project Akhir mata kuliah Data Wrangling, Kelompok 07, kelas Sada 25 G.

---

## Alur pengerjaan

```
Akuisisi (6 sumber)
  → Praolah spasial (ArcGIS/ArcMap: proyeksi, masking, fishnet 25 × 25 km)
  → Integrasi (griding + merge, lalu agregasi harian → tahunan)
  → Profiling & cleansing (NaN, duplikat, format)
  → Outlier (IQR + clipping) & normalisasi (Min-Max)
  → Feature engineering & analisis korelasi
  → Pemodelan (5 model × 3 spesies)
  → Web app WaldRaum
```

## Sumber data

| Data | Penyedia | Format | Keterangan |
|---|---|---|---|
| Sebaran habitat *Pongo* sp. | [IUCN Red List](https://www.iucnredlist.org) | SHP | 333 titik acak per spesies dari poligon sebaran |
| Cuaca harian historis | [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api) | JSON → CSV | 36 variabel harian, 1 Jan 2023 – 1 Jan 2024 |
| Tutupan lahan 2025 | [MapBiomas Indonesia](https://plataforma.mapbiomas.org/projects/mapbiomas/indonesia) | TIF | 21 kelas tutupan lahan |
| Batas administratif | [geoBoundaries](https://www.geoboundaries.org) | SHP | Batas daratan untuk masking dan grid |
| Kawasan lindung | [WDPA / Protected Planet](https://www.protectedplanet.net) | SHP | Rilis November 2026 |
| Biodiversitas tumbuhan pakan | [GBIF](https://doi.org/10.15468/s55f2k) | TXT → CSV | 18 famili tumbuhan pakan orangutan |

Beberapa sumber mengharuskan registrasi atau *login* sebelum data bisa diunduh. Kuota gratis Open-Meteo yang terbatas (sekitar 80 permintaan per perangkat per hari) membuat pengambilan 1.705 titik cuaca dibagi ke beberapa perangkat. Karena itu data cuaca tersimpan dalam beberapa potongan CSV (`_00.csv`, `_01.csv`, dan seterusnya).

## Struktur repositori

```
.
├── data/
│   ├── csv/
│   │   ├── raw/
│   │   │   ├── 00_iucn/            # titik sampel dari poligon IUCN
│   │   │   ├── 01_inaturalist/     # hasil awal API iNaturalist (tidak dipakai di model akhir)
│   │   │   ├── 02_cuaca_iklim/     # cuaca Open-Meteo: PA, PT, PP, TRTS, PREDS
│   │   │   ├── 03_landcover/       # grid 25 km + persentase tutupan lahan
│   │   │   ├── 04_pendukung/       # kawasan lindung (WDPA)
│   │   │   └── 05_biodiversity/    # data GBIF tumbuhan pakan dan sampling
│   │   └── clean/                  # hasil integrasi
│   ├── json/                       # label tutupan lahan, kode cuaca, minmax_scaler, clip_bounds, dll.
│   ├── html/                       # peta sebaran dan peta hasil prediksi
│   └── img/                        # aset gambar web app
├── doc/jurnal_ref/                 # jurnal referensi
├── input/input.json                # input dari web app (koordinat, spesies, model)
├── models/                         # 15 model .joblib (5 model × 3 spesies)
├── output/                         # hasil prediksi dan cuaca untuk web app
├── source/
│   ├── APP.py                              # web app Streamlit
│   ├── API.py                              # kelas API Open-Meteo dan iNaturalist
│   ├── UTILS.py, paths.py                  # utilitas pencarian file
│   ├── data_acquisitionnya_disini_yah.py   # akuisisi data (SHP → titik, API cuaca)
│   ├── sampling.py                         # sampling pseudo-absence TRTS dan PREDS
│   ├── create_map.py                       # pembuatan peta folium
│   ├── data_wranglingnya_disini_yah.ipynb  # notebook wrangling, EDA, dan pemodelan
│   └── process_ml/
│       ├── process_integrate.py            # integrasi, agregasi, feature engineering
│       └── process_data.py                 # pipeline prediksi untuk web app
└── requirements.txt
```

Data geospasial mentah (`data/geospasial/`, berisi SHP dan TIF) tidak ikut diunggah karena ukurannya besar.

## Cara menjalankan

### 1. Instalasi

```bash
git clone https://github.com/DorberkWilliamFreivar/pongo-sp-alternate-habitat-analyses.git
cd pongo-sp-alternate-habitat-analyses
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Menjalankan web app

> [!WARNING]
> **Prediksi di web app bergantung pada Open-Meteo API.** Setiap kali tombol prediksi ditekan, web app meminta data cuaca setahun ke Open-Meteo. Dengan kuota gratis, batasnya adalah:
>
> - **maksimal 80 prediksi per hari untuk setiap perangkat**, dan
> - **maksimal 40 request per jam**.
>
> Jika batas ini terlampaui, permintaan ke API akan ditolak dan prediksi tidak bisa dijalankan sampai kuotanya kembali tersedia. Hindari menekan tombol prediksi berulang kali untuk koordinat yang sama. Web app juga membutuhkan koneksi internet.

Jalankan dari **root repositori**, karena fungsi pencarian file (`FUNCTION_UTILS.get_file`) mencari berkas mulai dari folder kerja saat ini.

```bash
streamlit run source/APP.py
```

Di halaman **Input Prediksi**, pilih spesies, pilih model, lalu masukkan koordinat (atau klik peta). Web app akan:

1. mengambil data cuaca setahun di koordinat tersebut dari Open-Meteo,
2. mengagregasi data menjadi fitur tahunan dan menambahkan fitur turunan,
3. melakukan *clipping* dan penskalaan dengan `clip_bounds.json` dan `minmax_scaler.json`,
4. memprediksi dengan model `.joblib` sesuai pilihan, lalu
5. menampilkan probabilitas, kelas (ambang 80%), elevasi, kawasan konservasi, dan rata-rata iklim setahun.

### 3. Menjalankan ulang pipeline data

1. **Akuisisi**: `source/data_acquisitionnya_disini_yah.py`. Aktifkan tahapan yang dibutuhkan di `MAIN.run_main()`. Untuk tahap SHP, folder `data/geospasial/` harus tersedia.
2. **Sampling pseudo-absence**: `source/sampling.py`
3. **Wrangling, EDA, dan pemodelan**: jalankan `source/data_wranglingnya_disini_yah.ipynb` dari atas ke bawah.

## Metodologi singkat

- **Grid 25 × 25 km.** Ukuran ini cukup merepresentasikan karakter wilayah. Grid 10 km terlalu kecil (data jadi jarang, nilai cuaca reanalisis berulang), sedangkan grid 30 km terlalu besar (tutupan lahan bercampur).
- **Pseudo-absence.** Kelas 0 (TRTS, 410 titik) diambil dari grid yang tidak cocok bagi orangutan, misalnya hutan di bawah 1%, permukiman di atas 35%, atau sawit di atas 60%. Titik prediksi (PREDS, 296 titik) diambil dari kawasan konservasi dengan tutupan hutan di atas 75%.
- **Agregasi.** Sebanyak 366 baris harian per titik diringkas menjadi 1 baris tahunan (modus, mean, min, max, sum, dan rata-rata sirkular untuk arah angin).
- **Cleansing.** Data cuaca Open-Meteo lengkap tanpa NaN. Baris *P. pygmaeus* di luar Indonesia dihapus (333 → 276), dan `food_spp` yang kosong diisi -1.
- **Outlier dan skala.** Outlier dideteksi dengan IQR tetapi tidak dihapus, lalu dikendalikan dengan *clipping* persentil 1–99. Setelah itu fitur dinormalisasi dengan Min-Max dari data latih.
- **Fitur.** Ada 10 fitur iklim turunan. Fitur tutupan lahan tidak dipakai di model untuk mencegah *label leakage*, karena TRTS dipilih berdasarkan tutupan lahan.
- **Split.** Data dibagi 80:20 berbasis grid (*spatial block*) agar tidak terjadi kebocoran spasial.

## Hasil

F1 pada data uji (ambang 0,80):

| Model | *P. abelii* | *P. tapanuliensis* | *P. pygmaeus* |
|---|---|---|---|
| KNN | 0,945 | 0,951 | 0,791 |
| Random Forest | 0,937 | 0,933 | 0,729 |
| SVM | 0,919 | 0,968 | 0,923 |
| Logistic Regression | 0,919 | 0,942 | 0,773 |
| HistGradientBoosting | 0,977 | 0,867 | 0,880 |

Semua model mencapai ROC AUC ≥ 0,97, sehingga skor saja tidak cukup untuk memilih model. HistGradientBoosting pada *P. abelii* terlalu percaya diri: model ini hampir hanya bertumpu pada `daylight_duration_mean` dan tetap memprediksi kelas 1 pada uji koordinat gurun. Dengan mempertimbangkan skor dan sebaran *feature importance*, model yang disarankan adalah:

| Spesies | Model yang disarankan |
|---|---|
| *P. abelii* | KNN atau Random Forest |
| *P. tapanuliensis* | SVM |
| *P. pygmaeus* | KNN atau Random Forest, dengan SVM sebagai pembanding |

Karena itu kelima model tetap disediakan di web app supaya hasilnya bisa dibandingkan langsung. Hasil prediksi adalah indikasi kemiripan kondisi lingkungan dan perlu diverifikasi lapangan sebelum dipakai untuk keputusan konservasi.

## Tim

Kelompok 02, kelas Sada 25 G:

- Abdullah Mubarok (25031554009)
- Doni Wahana Putra (25031554248)
- M. Raditya Rafli Aldiansyah (25031554063)

## Referensi utama

- Munawira, Rukmaniza, Firdus, & Allaily. (2024). Perilaku makan dan jenis pakan orangutan (*Pongo* sp.). *JICN, 1*(6), 9653–9663.
- Barbet-Massin, M., Jiguet, F., Albert, C. H., & Thuiller, W. (2012). Selecting pseudo-absences for species distribution models. *Methods in Ecology and Evolution, 3*(2), 327–338.
- Roberts, D. R., dkk. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography, 40*(8), 913–929.
- Runfola, D., dkk. (2020). geoBoundaries: A global database of political administrative boundaries. *PLoS ONE, 15*(4), e0231866.
- Zippenfenig, P. (2023). *Open-Meteo.com Weather API*. Zenodo.
- Pedregosa, F., dkk. (2011). Scikit-learn: Machine learning in Python. *JMLR, 12*, 2825–2830.

Daftar pustaka lengkap ada di laporan akhir proyek.

Link PPT: [PPT](https://canva.link/sqfxw9l82aab2i3)      
Link Drive Laporan Akhir: [Laporan Akhir](https://drive.google.com/drive/folders/17uSJZRgyQcGvQSiOmNGEeJau4lBSywTV?usp=sharing)     
Link Drive Sitasi GBIF: [Sitasi](https://drive.google.com/file/d/1GFzvQlLytNJIwYfe6tLFnRi_s74wQHpH/view?usp=sharing)

