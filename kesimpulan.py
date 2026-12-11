import streamlit as st

import ui

ui.page_head("Bali", "Kesimpulan", "Terbukti atau nggak?", "Semua temuan utama dalam satu halaman, dikelompokkan menurut kekuatan buktinya.")
rows = [("kuat", "Kepuasan terutama berkaitan dengan objek, bukan profil wisatawan", "ε² objek 0,089 vs ≤ 0,004; AUC 0,671 vs 0,544", "faktor"),
        ("kuat", "Tujuh objek ramai terbukti di bawah median kepuasan", "CI 95% ketujuhnya di bawah 4,12", "objek"),
        ("kuat", "Hanya Semeru, Jomblang, dan Khayangan yang terbukti sebagai permata tersembunyi", "CI di atas median", "objek"),
        ("kuat", "Asal wisatawan berkaitan dengan wilayah yang dipilih", "V = 0,233; Indonesia → Malang z = +43", "asal"),
        ("kuat", "Waterbom condong ke keluarga; Tanah Lot–Uluwatu sering digabung", "z = +56,6; Fisher p < 0,001", "gaya"),
        ("kuat", "Yogyakarta lebih rendah meski tipe objek diperhitungkan", "OR 0,40 (0,33–0,49)", "destinasi"),
        ("kuat", "Regresi logistik lebih layak daripada KNN", "recall tidak puas 0,600 vs 0,151", "model"),
        ("lemah", "Rating antarwilayah berbeda", "ε² = 0,006", "destinasi"), ("lemah", "Gaya perjalanan berbeda antarwilayah dan antarasal", "V = 0,121 dan 0,133", "gaya"),
        ("lemah", "Pola musiman; penjelajah lintas wilayah lebih banyak domestik", "w ≤ 0,097; V = 0,134", "waktu"),
        ("tidak", "Malang lebih memuaskan setelah tipe objek diperhitungkan", "OR 0,91; p = 0,53", "destinasi"),
        ("tidak", "Sempu, Jodipan, Ramayana, dan Sewu lebih unggul dari rata-rata", "CI memuat median", "objek"),
        ("tidak", "Sempu × Teman, Jomblang × Teman, Sewu × Pasangan", "tidak lolos batas Bonferroni", "gaya"),
        ("tidak", "Kepuasan Malang dan Yogyakarta bergantung bulan", "p = 0,35 dan 0,43", "waktu")]
tabs = st.tabs(["Terbukti", "Terbukti, efek kecil", "Tidak terbukti"])
for tab, lv in zip(tabs, ["kuat", "lemah", "tidak"]):
    with tab:
        for k, a, b, pg in [r for r in rows if r[0] == lv]:
            c1, c2 = st.columns([5, 1])
            with c1:
                ui.bukti(k, b, a, "")
            with c2:
                st.page_link(f"views/{pg}.py", label="Lihat bukti", icon=":material/arrow_forward:")
ui.intinya("Yang paling ramai belum tentu yang paling memuaskan, dan kepuasan paling banyak berkaitan dengan <b>objeknya</b>.")
ui.card("Keterbatasan", ["Ulasan bukan jumlah kunjungan; angka menggambarkan pengguna TripAdvisor yang menulis ulasan.",
                         "Data timpang (Bali 87,5% ulasan, Malang 827) dan sekitar 99% berasal dari sebelum 2020.",
                         "Semua hubungan adalah asosiasi, bukan sebab-akibat.",
                         "Banyak tipe objek hanya berisi satu objek, dan tidak ada TripID untuk melihat urutan perjalanan."])
