# Dashboard Pariwisata Bali · Malang · Yogyakarta

Dashboard Streamlit untuk Final Project Analisis Data Statistik (ITS).

## Menjalankan secara lokal
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Struktur
- `app.py`: navigasi sidebar (dikelompokkan per sub-bab)
- `ui.py`: warna, komponen tampilan, dan fungsi pemuat data
- `views/`: satu file per halaman. Sengaja tidak dinamai `pages/` supaya Streamlit tidak membuat menu otomatis
- `data/`: dataset mentah
- `results/`, `results2/`: hasil analisis yang sudah dihitung (dibuat oleh `compute_results.py` dan `extra_analysis.py`)
- `assets/`: logo dan foto wilayah

## Deploy ke Streamlit Community Cloud
Commit semua folder di atas, termasuk `data/`, `results/`, dan `results2/`. Main file: `app.py`.
Kalau folder hasil tidak ada, aplikasi akan menghitung ulang saat pertama dibuka (lebih lama).
