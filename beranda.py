import streamlit as st

import ui

h = f"""<div class="hero"><div class="ph" style="background-image:url({ui.img64('bali.jpg')})"><span>Bali</span></div>
<div class="ph" style="background-image:url({ui.img64('malang.jpg')})"><span>Malang</span></div>
<div class="ph" style="background-image:url({ui.img64('jogja.jpg')})"><span>Yogyakarta</span></div>
<div class="ov"><div class="k">Final Project Analisis Data Statistik · ITS</div>
<h1>Ramai belum tentu memuaskan.</h1>
<p>Kami membaca 49.208 ulasan TripAdvisor tentang 30 objek wisata di Bali, Malang, dan Yogyakarta untuk mencari tahu objek mana yang benar-benar
bikin wisatawan puas, siapa yang datang ke mana, dan apa yang sebaiknya dilakukan pengelola maupun wisatawan.</p></div></div>"""
st.markdown(h, unsafe_allow_html=True)
ui.kpis([("49.208", "ulasan yang dianalisis"), ("33.530", "pengguna TripAdvisor"), ("30", "objek wisata, 10 per wilayah"), ("2013–2022", "periode kunjungan", True)])
st.write("")
ui.intinya("<b>Pesan kuncinya:</b> objek yang paling ramai belum tentu yang paling memuaskan. Dan dari semua faktor yang kami uji, "
           "<b>objeknya sendiri</b> yang paling berkaitan dengan puas atau tidaknya wisatawan, jauh di atas asal atau gaya perjalanan mereka.")

st.subheader("Tebak dulu, yuk")
st.caption("Tiga pertanyaan singkat sebelum mulai. Jawabanmu tidak disimpan.")
q = [("Dari tiga wilayah ini, mana yang ulasannya paling sering memberi rating 4–5?", ["Bali", "Malang", "Yogyakarta"], "Malang",
      "Malang, dengan 85,4% ulasan puas. Tapi tunggu dulu: di halaman <i>Bali vs Malang vs Jogja</i> kamu akan lihat keunggulan ini ternyata datang dari objeknya, bukan dari Malang-nya."),
     ("Kuta Beach diulas lebih dari 2.600 kali. Rating rata-ratanya kira-kira berapa?", ["4,6", "4,1", "3,4"], "3,4",
      "3,41, terendah dari 30 objek. Ramai sekali, tapi paling sering mengecewakan."),
     ("Kalau mau menebak apakah seseorang akan puas, info mana yang lebih berguna?", ["Asal dan gaya perjalanannya", "Objek yang dia kunjungi"], "Objek yang dia kunjungi",
      "Objeknya. Model yang hanya tahu profil wisatawan nyaris setara tebakan acak (AUC 0,544), sedangkan model yang tahu objeknya naik ke 0,671.")]
cols = st.columns(3)
for col, (qq, opts, ans, why) in zip(cols, q):
    with col:
        st.markdown(f'<div class="card" style="height:auto"><h4>{qq}</h4></div>', unsafe_allow_html=True)
        pick = st.radio(qq, opts, index=None, key=qq, label_visibility="collapsed")
        if pick:
            (st.success if pick == ans else st.warning)(("Tepat! " if pick == ans else "Belum tepat. ") + "")
            st.markdown(f'<div class="src" style="font-size:13px;margin-top:0">{why}</div>', unsafe_allow_html=True)

st.subheader("Cara membaca dashboard ini")
st.markdown("Dengan hampir 50 ribu ulasan, perbedaan sekecil apa pun bisa lolos uji statistik. Jadi setiap temuan kami beri satu dari tiga label:")
a, b, c = st.columns(3)
with a:
    ui.bukti("kuat", "Contoh", "Lolos uji dan efeknya cukup besar", "Aman dijadikan dasar keputusan.")
with b:
    ui.bukti("lemah", "Contoh", "Lolos uji, tapi efeknya kecil", "Memang ada, tapi bedanya tipis. Tidak kami jadikan dasar utama.")
with c:
    ui.bukti("tidak", "Contoh", "Terlihat di grafik, tapi tidak lolos uji", "Bisa jadi cuma kebetulan. Tidak kami pakai untuk rekomendasi.")
st.caption("Di bawah setiap label ada tombol **Detail statistik** untuk yang ingin melihat angka ujinya (p-value, ukuran efek, interval kepercayaan).")

st.subheader("Mau mulai dari mana?")
x1, x2, x3, x4 = st.columns(4)
for col, (pth, t, d) in zip([x1, x2, x3, x4], [("views/objek.py", "Ramai vs Memuaskan", "Objek mana yang ramai tapi mengecewakan, dan mana permata tersembunyinya."),
                                                ("views/asal.py", "Asal Wisatawan", "Siapa datang ke mana: Malang domestik, Bali Australia, Jogja Amerika–Eropa."),
                                                ("views/liburan.py", "Rencanakan Liburanmu", "Pilih destinasi dan gaya perjalanan, dapatkan rekomendasi berbasis data."),
                                                ("views/kesimpulan.py", "Terbukti atau Nggak?", "Ringkasan semua temuan: mana yang terbukti, mana yang tidak.")]):
    with col:
        st.markdown(f'<div class="card" style="height:auto"><h4>{t}</h4><div style="font-size:13.5px;color:#4A5F80">{d}</div></div>', unsafe_allow_html=True)
        st.page_link(pth, label="Buka halaman", icon=":material/arrow_forward:")
