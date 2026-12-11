import numpy as np
import plotly.graph_objects as go
import streamlit as st

import ui

X, d = ui.extra(), ui.master()["dedup"]
ui.page_head("Malang", "Destinasi", "Bali vs Malang vs Jogja: siapa paling memuaskan?",
             "Sekilas Malang juara. Tapi setelah kami perhitungkan jenis objeknya, ceritanya berubah.")
cols = st.columns(3)
txt = {"Bali": "Pantai, pura, dan wisata alam. Paling banyak diulas, didominasi pasangan dan wisatawan Australia.",
       "Malang": "Taman nasional dan gunung. Ulasannya paling sedikit, tapi paling sering puas. Mayoritas wisatawan domestik.",
       "Yogyakarta": "Gunung, candi, pasar, dan museum. Paling sering diulas rombongan teman, rating-nya paling rendah."}
hb, nrev = X["high_by_dest"], d.groupby("Destination").size()
for col, w in zip(cols, ui.W):
    m = d[d.Destination == w].Rating.mean()
    col.markdown(f'<div class="dest"><div class="img" style="background-image:url({ui.img64(ui.PHOTO[w])})"><span>{w}</span></div>'
                 f'<div class="b"><span class="chip">{ui.th(nrev[w])} ulasan</span><span class="chip y">{ui.c1(hb[w])}% puas</span>'
                 f'<span class="chip g">rata-rata {ui.c2(m)}</span><br>{txt[w]}</div></div>', unsafe_allow_html=True)
st.write("")
c1, c2 = st.columns([1.1, 1])
with c1:
    f = go.Figure(go.Bar(x=ui.W, y=[hb[w] for w in ui.W], marker_color=[ui.WC[w] for w in ui.W], text=[f"<b>{ui.c1(hb[w])}%</b>" for w in ui.W],
                         textposition="outside", cliponaxis=False))
    f.update_layout(title="Persentase ulasan yang memberi rating 4–5", yaxis=dict(range=[50, 92], title="% ulasan puas"), bargap=0.45)
    ui.show(f, 360)
with c2:
    kw = X["kw_dest_user"]
    ui.bukti("lemah", "Kruskal-Wallis + Dunn", "Ketiganya memang berbeda, tapi bedanya tipis",
             "Semua pasangan wilayah berbeda nyata, tetapi wilayah hanya menjelaskan sekitar 0,6% variasi rating. Rata-rata wilayah menyembunyikan perbedaan yang jauh lebih besar antarobjek.",
             f"- Unit uji: rata-rata rating per **pengguna × wilayah** (n = {ui.th(kw['n'])}), supaya pengguna yang menulis banyak ulasan tidak dihitung berulang.\n"
             f"- H = {ui.c1(kw['H'])}, {ui.pv(kw['p'])}, ε² = {ui.c3(kw['eps2'])} (di bawah batas efek kecil 0,01).\n"
             "- Uji lanjut Dunn dengan koreksi Holm: Malang–Yogyakarta, Bali–Yogyakarta, dan Bali–Malang semuanya p < 0,001.")
    st.dataframe(ui.r2("dunn_dest").assign(Pasangan=lambda x: x.A + " vs " + x.B, z=lambda x: x.z.round(2),
                                           p_Holm=lambda x: x.p_holm.map(ui.pv))[["Pasangan", "z", "p_Holm"]], hide_index=True, width="stretch")

st.subheader("Plot twist: Malang unggul karena objeknya")
orc = ui.r2("or_ci").set_index("Fitur")
c1, c2 = st.columns([1.1, 1])
with c1:
    f = go.Figure()
    for k, l, c in [("Destination: Malang", "Malang", ui.GOLD), ("Destination: Yogyakarta", "Yogyakarta", ui.TEAL)]:
        r = orc.loc[k]
        f.add_scatter(x=[r.OR], y=[l], mode="markers+text", marker=dict(size=16, color=c, line=dict(color=ui.NAVY, width=1)),
                      error_x=dict(type="data", symmetric=False, array=[r.hi - r.OR], arrayminus=[r.OR - r.lo], color=c, thickness=3, width=8),
                      text=[f"<b>{ui.c2(r.OR)}</b>  ({ui.c2(r.lo)}–{ui.c2(r.hi)})"], textposition="top center", showlegend=False,
                      hovertemplate=f"{l}: OR %{{x:.2f}}<extra></extra>")
    f.add_vline(x=1, line=dict(color=ui.NAVY, width=1.5))
    f.add_annotation(x=1, y=1.7, text="1 = sama dengan Bali", showarrow=False, xanchor="left", xshift=4, font=dict(size=11, color="#4A5F80"))
    f.update_layout(title="Peluang ulasan puas dibanding Bali, setelah jenis objek diperhitungkan",
                    xaxis=dict(type="log", range=[np.log10(0.25), np.log10(1.8)], tickvals=[0.3, 0.5, 0.7, 1, 1.5], ticktext=["0,3", "0,5", "0,7", "1", "1,5"],
                               title="Odds ratio (garis = selang kepercayaan 95%)", showgrid=True, gridcolor="#EEF2F7"), yaxis=dict(range=[-0.6, 2]))
    ui.show(f, 330)
with c2:
    ui.bukti("tidak", "Regresi logistik", f"Malang: odds ratio {ui.c2(orc.loc['Destination: Malang','OR'])}, {ui.pv(orc.loc['Destination: Malang','p'])}",
             "Begitu jenis objeknya disamakan, Malang tidak lagi lebih memuaskan daripada Bali. Keunggulannya datang dari Bromo dan Semeru, yang memang jenis objek berating tinggi.")
    ui.bukti("kuat", "Regresi logistik", f"Yogyakarta: odds ratio {ui.c2(orc.loc['Destination: Yogyakarta','OR'])}, {ui.pv(orc.loc['Destination: Yogyakarta','p'])}",
             "Yogyakarta tetap lebih rendah walaupun jenis objeknya sudah diperhitungkan. Ada sesuatu pada pengalaman berwisata di sana yang perlu dievaluasi.",
             "Model: rating 4–5 ~ wilayah + jenis perjalanan + asal + tipe objek + kuartal, dengan standard error diklaster per pengguna. "
             "Odds ratio < 1 berarti peluang memberi rating 4–5 lebih kecil daripada Bali.")
    ui.fun("Tahukah kamu?", "Hampir separuh ulasan Malang (381 dari 827) berasal dari satu objek saja: <b>Bromo Tengger Semeru</b>.")
ui.src()
