import plotly.graph_objects as go
import streamlit as st

import ui

ui.page_head("Bali", "Tentang data", "Dari 52.930 transaksi menjadi 49.208 ulasan",
             "Sebelum menarik kesimpulan, kami pastikan dulu datanya bersih dan keputusan pembersihannya tidak mengubah hasil.")
ui.kpis([("52.930", "transaksi awal"), ("−3.722", "kandidat duplikasi", True), ("49.208", "ulasan dianalisis"), ("0", "nilai kosong")])
st.write("")
c1, c2 = st.columns([1.05, 1])
with c1:
    f = go.Figure(go.Funnel(y=["Transaksi awal", "Setelah integrasi 7 tabel", "Setelah hapus kandidat duplikasi"], x=[52930, 52930, 49208],
                            textinfo="value", texttemplate="%{value:,.0f}", marker=dict(color=[ui.SKY, ui.BLUE, ui.NAVY]),
                            connector=dict(fillcolor="#E3F1FB")))
    f.update_layout(title="Alur data", margin=dict(l=10, r=10, t=50, b=10))
    ui.show(f, 300)
    ui.card("Yang kami lakukan", ["Menggabungkan Transaction dengan User, Item, Mode, Type, Country, dan Continent tanpa ada baris yang hilang. City dan Region tidak dipakai.",
                                 "Menyeragamkan penulisan nama negara yang tidak konsisten.",
                                 "Menandai <b>kandidat duplikasi</b>: pengguna, objek, tahun, bulan, jenis perjalanan, dan rating yang sama persis (3.722 baris).",
                                 "Membuat variabel baru: wilayah, asal (domestik/internasional), kelompok geografis, kuartal, dan rating tinggi (4–5)."])
with c2:
    sen = ui.r1("sensitivitas_dup")
    rows = []
    for w in ui.W:
        a = sen[(sen.Destination == w) & (sen.Versi == "Seluruh transaksi")].iloc[0]
        z = sen[(sen.Destination == w) & (sen.Versi != "Seluruh transaksi")].iloc[0]
        rows.append({"Wilayah": w, "Ulasan sebelum": ui.th(a.n_record), "Ulasan sesudah": ui.th(z.n_record),
                     "Rating sebelum": ui.c2(a.rating_mean), "Rating sesudah": ui.c2(z.rating_mean)})
    st.markdown("**Apakah menghapus kandidat duplikasi mengubah hasil?**")
    st.dataframe(rows, hide_index=True, width="stretch")
    ui.bukti("kuat", "Uji sensitivitas", "Urutan rating wilayah tetap sama", "Yogyakarta paling terdampak (6.931 → 5.331 ulasan), tapi urutan Malang > Bali > Yogyakarta tidak berubah. "
             "Jadi kesimpulan tidak bergantung pada keputusan ini.")
    ui.fun("Catatan kecil", "Deskripsi dataset menyebut periode Oktober 2022–Januari 2023, padahal isi datanya mencatat kunjungan <b>Januari 2013 sampai Oktober 2022</b>.")
ui.intinya("Satu hal yang perlu diingat di semua halaman: angka di sini adalah <b>jumlah ulasan</b> dari pengguna TripAdvisor, bukan jumlah wisatawan yang benar-benar datang.")
