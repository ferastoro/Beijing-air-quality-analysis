# 🌫️ Beijing Air Quality Dashboard

Dashboard interaktif untuk menganalisis kualitas udara (PM2.5) di stasiun pemantauan kota Beijing, Tiongkok (2013–2017).

## 📋 Deskripsi Proyek

Proyek ini melakukan analisis data pada **Air Quality Dataset** dari 12 stasiun pemantauan di Beijing. Analisis menjawab dua pertanyaan bisnis utama:

1. **Bagaimana tren rata-rata konsentrasi PM2.5 per tahun** di seluruh stasiun pemantauan? Apakah ada perbaikan kualitas udara dari 2013 hingga 2017?
2. **Pada jam berapa dalam sehari konsentrasi PM2.5 paling tinggi dan paling rendah?** Bagaimana pola harian polusi udara di Beijing?

Selain itu, diterapkan **analisis lanjutan** berupa kategorisasi PM2.5 ke dalam kelompok **AQI (Air Quality Index)** menggunakan metode binning berdasarkan standar US EPA.

## 📁 Struktur Direktori

```
submission/
├── dashboard/
│   ├── main_data.csv       # Data bersih hasil preprocessing
│   └── dashboard.py        # Aplikasi Streamlit
├── data/
│   ├── PRSA_Data_Aotizhongxin_*.csv
│   ├── PRSA_Data_Changping_*.csv
│   └── ... (12 file CSV)
├── notebook.ipynb          # Notebook analisis data lengkap
├── README.md               # File ini
├── requirements.txt        # Daftar dependensi library
└── url.txt                 # URL dashboard (jika sudah di-deploy)
```

## 🚀 Cara Menjalankan Dashboard

### 1. Persiapan Environment

Pastikan Python sudah terinstal. Disarankan menggunakan virtual environment atau Conda.

```bash
# (Opsional) Buat virtual environment
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Jalankan Dashboard

```bash
cd dashboard
streamlit run dashboard.py
```

Dashboard akan otomatis terbuka di browser pada `http://localhost:8501`.

## 📊 Fitur Dashboard

| Tab | Deskripsi |
|-----|-----------|
| 📈 **Tren Tahunan** | Bar chart + heatmap PM2.5 per tahun per stasiun |
| 🕐 **Pola Harian** | Rata-rata PM2.5 per jam + perbandingan per musim |
| 🗺️ **Perbandingan Stasiun** | Ranking stasiun & tren bulanan |
| 🔗 **Korelasi** | Heatmap korelasi antar variabel polutan & cuaca |
| 🏷️ **Kategori AQI** | Analisis lanjutan: distribusi berdasarkan AQI binning |

**Filter Interaktif:** Pilih stasiun, tahun, dan bulan untuk menyesuaikan tampilan semua grafik.

## 📦 Library yang Digunakan

- `pandas` — manipulasi dan analisis data
- `numpy` — komputasi numerik
- `matplotlib` — visualisasi data
- `seaborn` — visualisasi statistik
- `streamlit` — pembuatan dashboard interaktif

## 📝 Sumber Data

Dataset: [PRSA Air Quality Data](https://archive.ics.uci.edu/dataset/501/beijing+multi+site+air+quality+data)  
Periode: Maret 2013 – Februari 2017  
Stasiun: 12 stasiun pemantauan di Beijing, Tiongkok
