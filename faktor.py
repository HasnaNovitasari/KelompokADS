import numpy as np
import plotly.graph_objects as go
import streamlit as st

import ui

X = ui.extra()
ui.page_head("Yogyakarta", "Faktor kepuasan", "Apa yang bikin wisatawan puas?",
             "Kami bandingkan seberapa kuat setiap faktor membedakan rating: objeknya, wilayahnya, asal wisatawan, gaya perjalanan, sampai bulan kunjungan.")
ef = ui.r2("eff_rating")
c1, c2 = st.columns([1.2, 1])
with c1:
    f = go.Figure(go.Bar(y=ef.Faktor, x=ef.eps2, orientation="h", marker_color=[ui.BLUE if i < 2 else ui.GREY for i in range(len(ef))],
                         text=[f"<b>{ui.c3(v)}</b>" for v in ef.eps2], textposition="outside", cliponaxis=False))
    for xv, t in [(0.01, "efek kecil"), (0.08, "efek sedang")]:
        f.add_vline(x=xv, line=dict(color="#7A8AA3", dash="dot"))
        f.add_annotation(x=xv, y=5.6, text=t, showarrow=False, xanchor="left", xshift=3, font=dict(size=10.5, color="#7A8AA3"))
    f.update_layout(title="Seberapa kuat tiap faktor membedakan rating (ε²)", xaxis=dict(range=[0, 0.105], title="ε² dari uji Kruskal-Wallis"),
                    yaxis=dict(autorange="reversed", showgrid=False), bargap=0.35)
    ui.show(f, 400)
with c2:
    ui.bukti("kuat", "Kruskal-Wallis per faktor", "Objek wisata 15 kali lebih kuat dari wilayah",
             "Hanya objek (0,089) dan tipe objek (0,072) yang mencapai efek sedang. Wilayah, asal, gaya perjalanan, dan bulan semuanya di bawah batas efek kecil.",
             "ε² (epsilon kuadrat) menunjukkan berapa bagian variasi rating yang bisa dibedakan oleh suatu faktor. Patokan Tomczak & Tomczak (2014): 0,01 kecil, 0,08 sedang, 0,26 besar. "
             "Semua faktor signifikan (p < 0,001) karena datanya besar, jadi yang kami lihat adalah ukuran efeknya.")
    ui.fun("Gampangnya", "Kalau kamu ingin menebak seseorang bakal puas atau tidak, tanyakan <b>ke mana dia pergi</b>, bukan dari mana dia berasal.")

st.subheader("Tipe objek yang paling sering bikin puas")
orc = ui.r2("or_ci").set_index("Fitur")
tp = orc[orc.index.str.startswith("AttractionType") & (orc.n_ulasan >= 100)].sort_values("OR")
c1, c2 = st.columns([1.2, 1])
with c1:
    f = go.Figure()
    for k, r in tp.iterrows():
        l = f"{k.split(': ')[1]} ({int(r.n_objek)} objek)"
        c = ui.BLUE if r.lo > 1 else (ui.RED if r.hi < 1 else ui.GREY)
        f.add_scatter(x=[r.OR], y=[l], mode="markers", marker=dict(size=11, color=c), showlegend=False,
                      error_x=dict(type="data", symmetric=False, array=[r.hi - r.OR], arrayminus=[r.OR - r.lo], color=c, thickness=2, width=4),
                      hovertemplate=f"{l}<br>OR {ui.c2(r.OR)} ({ui.c2(r.lo)}–{ui.c2(r.hi)})<extra></extra>")
    f.add_vline(x=1, line=dict(color=ui.NAVY))
    f.update_layout(title="Odds ratio rating 4–5 dibanding Nature & Wildlife Areas",
                    xaxis=dict(type="log", range=[np.log10(0.3), np.log10(10)], tickvals=[0.3, 0.5, 1, 2, 4, 8], ticktext=["0,3", "0,5", "1", "2", "4", "8"],
                               title="Odds ratio (log) · biru = lebih sering puas, merah = lebih jarang", showgrid=True, gridcolor="#EEF2F7"),
                    yaxis=dict(showgrid=False))
    ui.show(f, 460)
with c2:
    m = X["or_model"]
    ui.bukti("kuat", "Regresi logistik", "Gua, taman air, dan museum sejarah paling sering memuaskan",
             "Dibanding wisata alam, perbandingan ulasan puas : tidak puas di gua sekitar 4 kali lebih besar, taman air 3,6 kali, museum sejarah 1,9 kali. "
             "Pantai dan air terjun justru hanya sekitar 0,4 kali.",
             f"Model signifikan: LR χ² = {ui.th(m['llr'])}, df = {m['df']}, p < 0,001, McFadden R² = {ui.c3(m['mcfadden'])}. Standard error diklaster per pengguna. "
             "Catatan: banyak tipe hanya berisi satu objek (gua = Jomblang Cave, taman air = Waterbom), jadi efek tipe sama dengan efek objek itu sendiri.")
    ui.fun("Cara membaca odds ratio", "Misalkan di objek wisata alam ada 3 ulasan puas untuk setiap 1 yang kurang puas. "
           "Odds ratio 4 berarti di objek gua perbandingannya kira-kira 12 banding 1.")
ui.src()
