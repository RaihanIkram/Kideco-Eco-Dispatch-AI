# 🚛 Eco-Dispatch AI

**Eco-Dispatch AI** adalah sistem pendukung keputusan (*Decision Support System*) berbasis *Machine Learning* yang dirancang untuk membantu optimalisasi distribusi armada *haul truck* pada operasi tambang terbuka.

Sistem ini memanfaatkan data operasional, cuaca, kondisi jalan, terrain, dan waktu operasi untuk:

- Memprediksi tingkat kemacetan operasional (*congestion level*)
- Mengestimasi waktu tempuh armada (*travel time*)
- Menghasilkan rekomendasi rute dispatch
- Melakukan simulasi berbagai skenario operasional

---

## 📌 Latar Belakang

Operasi hauling merupakan salah satu aktivitas paling kritis dalam pertambangan terbuka. Ketidakseimbangan distribusi armada pada area muat (*loading point*) dan area bongkar (*dumping point*) dapat menyebabkan antrean panjang, peningkatan *idle time*, pemborosan bahan bakar, dan penurunan produktivitas.

Eco-Dispatch AI dikembangkan sebagai prototipe sistem berbasis data yang membantu proses pengambilan keputusan dispatch secara lebih cepat, konsisten, dan adaptif terhadap kondisi operasional.

---

## ⚠️ Batasan Proyek

Saat ini Eco-Dispatch AI masih berupa **prototipe berbasis Jupyter Notebook** dan belum dikembangkan menjadi aplikasi dashboard atau sistem operasional yang siap digunakan di lingkungan produksi.

Fokus utama repository ini adalah:

- Simulasi dan pembangunan dataset operasional
- Rekayasa fitur (*feature engineering*)
- Pelatihan model machine learning
- Pengembangan recommendation engine
- Simulasi berbagai skenario operasional

Pengembangan dashboard interaktif direncanakan sebagai tahap lanjutan setelah validasi model selesai dilakukan.

---

## 📂 Struktur Notebook

### 01_openmines_pipeline/

Folder yang berisi kode sumber simulasi operasi hauling tambang berbasis OpenMines. Komponen ini digunakan untuk menghasilkan data operasional dasar yang menjadi fondasi seluruh proses analisis pada Eco-Dispatch AI.

Output dari pipeline ini digunakan sebagai sumber data awal sebelum dilakukan pembangunan fitur cuaca, jalan, terrain, dan proses machine learning.

### 02_weather_builder.ipynb

Membangun data cuaca operasional yang mencakup:

- Suhu
- Kelembapan
- Curah hujan
- Kecepatan angin
- Kondisi cuaca

### 03_mine_road_builder.ipynb

Membangun karakteristik jalan tambang seperti:

- Jenis jalan
- Panjang jalan
- Batas kecepatan
- Risiko jalan

### 04_terrain_builder.ipynb

Membangun karakteristik terrain dan medan operasional, meliputi:

- Kemiringan terrain
- Elevasi
- Hambatan gulir (*rolling resistance*)
- Risiko terrain

### 05_build_training_master.ipynb

Menggabungkan seluruh data hasil simulasi menjadi dataset utama yang siap digunakan untuk proses pelatihan model.

### 06_dataset_augmentation.ipynb

Melakukan augmentasi data untuk memperbanyak variasi kondisi operasional sehingga dataset menjadi lebih representatif.

### 07_train_baseline_model.ipynb

Melatih model Machine Learning utama:

#### Prediksi Kemacetan

- Random Forest Classifier
- Output: Tingkat kemacetan operasional

#### Estimasi Waktu Tempuh

- Random Forest Regressor
- Output: Estimasi waktu tempuh armada

Model yang telah dilatih disimpan dalam format `.joblib`.

### 08_dispatch_recommendation_engine.ipynb

Membangun mesin rekomendasi dispatch yang:

- Mengevaluasi alternatif rute
- Menghitung Dispatch Score
- Menentukan Risk Level
- Memilih rute terbaik
- Menghasilkan Dispatch Action

### 09_scenario_simulation.ipynb

Melakukan simulasi berbagai kondisi operasional seperti:

- Kondisi normal
- Hujan lebat
- Angin kencang
- Shift malam
- Terrain ekstrem

Tujuannya adalah mengevaluasi bagaimana rekomendasi dispatch berubah pada setiap kondisi.

---

## 🎯 Output Utama

Proyek ini menghasilkan:

- Dataset operasional hasil simulasi
- Model prediksi kemacetan
- Model estimasi waktu tempuh
- Rekomendasi dispatch
- Simulasi skenario operasional

---

## 🛠️ Teknologi yang Digunakan

- Python
- Jupyter Notebook
- Pandas
- NumPy
- Scikit-Learn
- Joblib

---

## 🚀 Pengembangan Selanjutnya

Tahap pengembangan berikutnya adalah membangun dashboard interaktif yang mampu menampilkan:

- Prediksi tingkat kemacetan
- Estimasi waktu tempuh
- Dispatch Score
- Risk Level
- Rekomendasi rute
- Simulasi skenario operasional

Dashboard direncanakan menggunakan Streamlit sebagai antarmuka pengguna.
