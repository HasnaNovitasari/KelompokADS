import streamlit as st

import ui

ui.page_head("Yogyakarta", "Rekomendasi untuk pengelola", "Benahi yang terbukti tertinggal, jaga yang terbukti unggul",
             "Semua rekomendasi di bawah punya dasar uji statistik. Yang tidak lolos uji sengaja tidak kami pakai.")
ui.intinya("<b>Prioritas lintas wilayah:</b> rating jauh lebih berkaitan dengan objek daripada profil wisatawan (ε² 0,089 vs ≤ 0,004; AUC 0,671 vs 0,544). "
           "Jadi perbaikan layanan, fasilitas, dan kebersihan objek adalah tuas utama. Penyesuaian segmen pasar hanya pelengkap.")
rec = {
    "Bali": [("Tinggi", "Evaluasi fasilitas dan kebersihan <b>Kuta</b> (3,41), <b>Seminyak</b> (3,81), <b>Tegenungan</b> (3,89), dan <b>Sanur</b> (3,97). Keempatnya terbukti di bawah median."),
             ("Sedang", "Jaga standar <b>Waterbom</b>, <b>Monkey Forest</b>, <b>Uluwatu</b>, <b>Tanah Lot</b>, <b>Nusa Dua</b>, dan <b>Tegalalang</b>."),
             ("Sedang", "Paketkan <b>Tanah Lot + Uluwatu</b> (lift 1,72; Fisher p < 0,001)."),
             ("Sedang", "Promosikan <b>Waterbom</b> ke keluarga (affinity 2,09; z = +56,6) dan sasar pasar Australia (z = +39).")],
    "Malang": [("Tinggi", "Jaga kualitas <b>Bromo</b> (4,61) dan <b>Semeru</b> (4,70). Keunggulan Malang bertumpu pada keduanya."),
               ("Tinggi", "Benahi <b>Malang City Square</b> (3,58; terbukti di bawah median)."),
               ("Sedang", "Sasar wisatawan domestik (z = +43) dan rombongan teman; siapkan layanan untuk puncak Agustus."),
               ("Rendah", "Perbanyak ulasan <b>Sempu</b>, <b>Jodipan</b>, dan <b>Goa Cina</b>; keunggulannya belum terbukti.")],
    "Yogyakarta": [("Tinggi", "Perbaiki pengalaman di <b>Keraton</b> (3,50), <b>Malioboro</b> (3,81), <b>Tamansari</b> (3,81), dan <b>Merapi</b> (4,05)."),
                   ("Tinggi", "Rating rendah tetap nyata setelah tipe objek dikendalikan (OR 0,40), jadi evaluasinya perlu menyeluruh, bukan per objek saja."),
                   ("Sedang", "Promosikan <b>Jomblang Cave</b> (4,50) dan <b>Ullen Sentalu</b> (4,21) yang terbukti di atas median."),
                   ("Sedang", "Sasar pasar Amerika–Eropa (z = +22 dan +7) dan wisatawan yang datang dari Bali.")]}
cls = {"Tinggi": "r", "Sedang": "y", "Rendah": "g"}
cols = st.columns(3)
for col, (w, it) in zip(cols, rec.items()):
    body = "".join(f'<div class="spot"><span class="chip {cls[p]}">Prioritas {p.lower()}</span><div class="d" style="font-size:13.5px;color:#24406E;margin-top:4px">{t}</div></div>'
                   for p, t in it)
    col.markdown(f'<div class="dest"><div class="img" style="background-image:url({ui.img64(ui.PHOTO[w])})"><span>{w}</span></div><div class="b">{body}</div></div>',
                 unsafe_allow_html=True)
st.write("")
ui.card("Yang sengaja tidak kami rekomendasikan", ["Paket Kuta–Waterbom untuk keluarga: aturannya hanya muncul di segmen solo (14 orang).",
                                                  "Paket objek di Malang (mis. Balekambang–Goa Cina): tidak ada aturan yang memenuhi syarat minimal 10 orang.",
                                                  "Promosi Sempu atau Jomblang khusus rombongan teman: afinitasnya tidak lolos uji.",
                                                  "Menyebut Malang “lebih memuaskan” secara umum: keunggulannya hilang setelah tipe objek diperhitungkan."])
