import pandas as pd
import streamlit as st

import ui

d = ui.master()["dedup"]
dest, aff = ui.r2("dest_sig"), ui.r2("aff_sig")
ui.page_head("Bali", "Rencanakan liburanmu", "Mau ke mana, sama siapa, kapan?",
             "Pilih destinasi dan gaya perjalananmu. Rekomendasinya hanya memakai objek dan pola yang lolos uji statistik.")

DESC = {"Waterbom Bali": "taman air paling memuaskan dari 30 objek", "Nusa Dua Beach": "satu-satunya pantai yang terbukti unggul",
        "Sacred Monkey Forest Sanctuary": "hutan monyet di Ubud, paling ramai tapi tetap memuaskan", "Uluwatu Temple": "pura di tebing selatan",
        "Tanah Lot Temple": "pura di atas batu karang, cantik saat sore", "Tegalalang Rice Terrace": "terasering sawah di Ubud",
        "Bromo Tengger Semeru National Park": "lautan pasir dan matahari terbit, cocok untuk semua gaya perjalanan",
        "Mount Semeru Volcano": "puncak tertinggi Jawa, rating tertinggi dari 30 objek", "Khayangan Reflexology & Massage": "pilihan relaksasi setelah mendaki",
        "Jomblang Cave": "gua vertikal dengan cahaya surga", "Ullen Sentalu Museum": "museum budaya Jawa di lereng Merapi",
        "Ramayana Ballet at Prambanan": "sendratari dengan latar Candi Prambanan", "Sewu Temple": "kompleks candi Buddha dekat Prambanan",
        "Sempu Island": "pulau dengan laguna di selatan Malang", "Jodipan Colorful Village": "kampung warna-warni di tengah kota",
        "Goa Cina Beach": "pantai karang di selatan Malang"}
PAKET = {"Bali": [("Sore di pura tebing", "Tanah Lot + Uluwatu", "lift 1,72 · 635 orang"), ("Seharian di Ubud", "Tegalalang + Monkey Forest", "lift 1,13 · 2.210 orang"),
                  ("Bali selatan", "Kuta + Waterbom", "lift 1,44 · 383 orang (pola umum, bukan khusus keluarga)")]}

c1, c2, c3 = st.columns([1.05, 1.7, 0.8])
pick = c1.pills("Destinasi", ui.W, selection_mode="multi", default=["Bali"])
mode = c2.pills("Pergi bersama", ui.MODES, format_func=lambda x: ui.MID[x], default="Couples")
bln = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
mon = c3.selectbox("Bulan", bln, index=6)
if not pick:
    st.info("Pilih minimal satu destinasi dulu, ya.")
    st.stop()
mi = bln.index(mon) + 1
mo = pd.crosstab(d.VisitMonth, d.Destination, normalize="columns") * 100


def spot(r, extra=""):
    return (f'<div class="spot"><div class="n">{ui.short(r.Attraction)} {ui.stars(r.rating_mean)}</div>'
            f'<div class="d">{DESC.get(r.Attraction, r.AttractionType)} · {ui.th(r.n_review)} ulasan{extra}</div></div>')


for w in pick:
    st.markdown(f'<div class="ph-head" style="background-image:linear-gradient(90deg,rgba(11,42,99,.92),rgba(11,42,99,.4)),url({ui.img64(ui.PHOTO[w])});padding:18px 26px">'
                f'<div class="k">Rencana kamu</div><h2 style="margin:0">{w}</h2></div>', unsafe_allow_html=True)
    z = dest[dest.Destination == w]
    a, b, c = st.columns(3)
    with a:
        st.markdown("##### Wajib dikunjungi")
        st.caption("Rating terbukti di atas median 4,12")
        for _, r in z[z.vs_median.str.startswith("di atas")].sort_values("rating_mean", ascending=False).iterrows():
            st.markdown(spot(r), unsafe_allow_html=True)
    with b:
        st.markdown(f"##### Cocok untuk {ui.MID[mode].lower() if mode else 'kamu'}")
        st.caption("Objek yang lolos uji afinitas untuk gaya perjalananmu")
        s = aff[(aff.Destination == w) & (aff.VisitMode == mode) & aff.sig & (aff.Affinity > 1)].merge(z, on=["Attraction", "Destination"]) if mode else pd.DataFrame()
        if len(s):
            for _, r in s.sort_values("z", ascending=False).iterrows():
                warn = "" if r.rating_mean >= 4.12 else ' · <span class="chip r">rating di bawah median</span>'
                st.markdown(spot(r, f" · affinity {ui.c2(r.Affinity)}{warn}"), unsafe_allow_html=True)
        else:
            st.markdown('<div class="spot"><div class="d">Tidak ada objek yang condong nyata ke gaya perjalanan ini. Artinya objek wajib di sebelah kiri '
                        'sama cocoknya untukmu seperti untuk wisatawan lain.</div></div>', unsafe_allow_html=True)
        if w in PAKET:
            st.markdown("##### Paket yang sering digabung")
            for t, o, n in PAKET[w]:
                st.markdown(f'<div class="spot"><div class="n">{t}</div><div class="d">{o} · {n}</div></div>', unsafe_allow_html=True)
    with c:
        st.markdown("##### Atur ekspektasi")
        st.caption("Rating terbukti di bawah median")
        low = z[z.vs_median.str.startswith("di bawah")].sort_values("rating_mean")
        st.markdown("".join(f'<span class="chip r">{ui.short(r.Attraction)} ★ {ui.c2(r.rating_mean)}</span>' for _, r in low.iterrows()) or "–",
                    unsafe_allow_html=True)
        p = mo.loc[mi, w]
        ramai = "lebih ramai dari biasanya" if p > 9.5 else ("lebih sepi dari biasanya" if p < 7 else "normal")
        st.markdown("##### Soal waktu")
        st.markdown(f'<div class="spot"><div class="d"><b>{ui.c1(p)}%</b> ulasan {w} tercatat di bulan {mon} (rata-rata per bulan 8,3%): {ramai}. '
                    f'{"Kepuasan tidak berbeda antarbulan, jadi kapan pun berangkat tetap aman." if w != "Bali" else "Perbedaan kepuasan antarbulan di Bali nyaris nol."}</div></div>',
                    unsafe_allow_html=True)
    st.write("")

if len(pick) >= 2:
    combo = " + ".join(sorted(pick))
    n = ui.extra()["multi_combo"].get(combo, 0)
    st.subheader("Rute lintas wilayah")
    ui.fun("Kamu tidak sendirian", f"<b>{n}</b> pengguna TripAdvisor di data kami juga mengulas kombinasi <b>{combo}</b>.")
    nx = ui.r2("multi_next")
    g = nx.groupby(["from", "to", "Attraction"]).agg(n=("UserId", "nunique"), r=("Rating", "mean")).reset_index()
    cols = st.columns(len(pick))
    for col, w in zip(cols, pick):
        top = g[(g.to == w) & g["from"].isin(pick)].groupby("Attraction").agg(n=("n", "sum"), r=("r", "mean")).sort_values("n", ascending=False).head(4)
        with col:
            st.markdown(f"**Yang dipilih penjelajah di {w}**")
            for a_, r in top.iterrows():
                ok = "" if r.r >= 4.12 else ' <span class="chip r">di bawah median</span>'
                st.markdown(f'<div class="spot"><div class="n">{ui.short(a_)} {ui.stars(r.r)}</div><div class="d">{int(r.n)} penjelajah{ok}</div></div>', unsafe_allow_html=True)
    st.caption("Urutan dan durasi perjalanan adalah saran, bukan hasil data. Jumlah penjelajah per objek kecil, jadi bacalah sebagai gambaran.")
ui.src("Bintang = rata-rata rating dari 49.208 ulasan. “Terbukti” = selang kepercayaan 95% tidak memuat median 4,12; afinitas lolos uji residual Bonferroni.")
