"""Dashboard FP ADS: Preferensi, Rating, dan Segmentasi Wisatawan di Bali, Malang, dan Yogyakarta.
Jalankan: streamlit run app.py"""
from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="Ramai Belum Tentu Memuaskan · Bali, Malang, Yogyakarta",
    page_icon="🏝️",
    layout="wide",
    initial_sidebar_state="expanded",
)

import ui  # noqa: E402

ui.css()
ui.ensure_results()
ROOT = Path(__file__).parent

P = lambda f, t, i, **k: st.Page(f"{f}.py", title=t, icon=f":material/{i}:", **k)  # noqa: E731
PAGES = {
    "Mulai di sini": [
        P("beranda", "Beranda", "home", default=True),
        P("tentang_data", "Tentang Data", "dataset"),
    ],
    "Destinasi & objek": [
        P("destinasi", "Bali vs Malang vs Jogja", "compare_arrows"),
        P("objek", "Ramai vs Memuaskan", "bubble_chart"),
        P("faktor", "Apa yang Bikin Puas?", "star"),
    ],
    "Wisatawan": [
        P("asal", "Asal Wisatawan", "public"),
        P("gaya", "Gaya Perjalanan", "groups"),
        P("lintas", "Penjelajah Lintas Wilayah", "route"),
    ],
    "Pola kunjungan": [
        P("waktu", "Kapan Mereka Datang", "calendar_month"),
        P("paket", "Objek yang Sering Digabung", "link"),
    ],
    "Model prediksi": [
        P("model", "Bisa Ditebak Nggak?", "psychology"),
    ],
    "Rekomendasi": [
        P("pengelola", "Untuk Pengelola", "apartment"),
        P("liburan", "Rencanakan Liburanmu", "luggage"),
        P("kesimpulan", "Terbukti atau Nggak?", "fact_check"),
    ],
    "Lainnya": [
        P("explorer", "Jelajahi Data", "table_view"),
    ],
}

if (ROOT / "logo.svg").exists() and (ROOT / "icon.svg").exists():
    st.logo(str(ROOT / "logo.svg"), size="large", icon_image=str(ROOT / "icon.svg"))

pg = st.navigation(PAGES, position="sidebar", expanded=True)
with st.sidebar:
    st.markdown(
        '<div style="font-size:12px;line-height:1.5;color:#BFD3EA;margin-top:6px">'
        '49.208 ulasan · 33.530 pengguna · 30 objek<br>'
        'TripAdvisor, Jan 2013 – Okt 2022<br>FP Analisis Data Statistik B · ITS</div>',
        unsafe_allow_html=True,
    )
pg.run()
