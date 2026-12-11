import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import ui

d, X = ui.master()["dedup"], ui.extra()
ui.page_head("Malang", "Waktu kunjungan", "Kapan mereka datang?",
             "Ulasan memuncak sekitar 2016. Malang paling musiman, tapi kepuasannya tidak bergantung pada bulan.")
yr = pd.crosstab(d.VisitYear, d.Destination)
cols = st.columns(3)
for col, w in zip(cols, ui.W):
    s = yr[w]
    f = go.Figure(go.Scatter(x=s.index, y=s.values, mode="lines+markers", line=dict(color=ui.WC[w], width=3), fill="tozeroy",
                             fillcolor="rgba(125,187,232,.12)", hovertemplate="%{x}: %{y:,} ulasan<extra></extra>"))
    f.add_vrect(x0=2019.5, x1=2022.5, fillcolor="#EEF2F7", line_width=0, layer="below")
    f.update_layout(title=f"{w} · puncak {s.idxmax()}", xaxis=dict(tickvals=[2013, 2016, 2019, 2022]), yaxis=dict(title="ulasan"))
    with col:
        ui.show(f, 260)
st.caption("Area abu-abu = 2020–2022. Sekitar 99% ulasan berasal dari sebelum 2020, dan penurunannya sudah mulai sejak 2017. Data tidak bisa memastikan penyebabnya.")
mo = pd.crosstab(d.VisitMonth, d.Destination, normalize="columns") * 100
bln = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
c1, c2 = st.columns([1.3, 1])
with c1:
    f = go.Figure()
    for w in ui.W:
        f.add_scatter(x=bln, y=mo[w].values, mode="lines+markers", name=w, line=dict(color=ui.WC[w], width=3.5 if w == "Malang" else 2.2))
    f.add_annotation(x="Agu", y=mo.loc[8, "Malang"], text="<b>Malang, Agustus 15,0%</b>", ax=-80, ay=-10, arrowcolor=ui.GOLD, font=dict(color="#9A6B00"))
    f.add_annotation(x="Feb", y=mo.loc[2, "Malang"], text="<b>Februari 4,7%</b>", ax=40, ay=30, arrowcolor=ui.GOLD, font=dict(color="#9A6B00"))
    f.update_layout(title="Proporsi ulasan per bulan di tiap wilayah", yaxis=dict(title="% ulasan wilayah", range=[3, 17]))
    ui.show(f, 400)
with c2:
    g = X["month_gof"]
    ui.bukti("lemah", "Uji goodness-of-fit per wilayah", f"Malang paling musiman (w = {ui.c3(g['Malang']['w'])})",
             "Semua wilayah tidak rata sepanjang tahun, tapi efeknya kecil. Malang tiga kali lebih musiman dari Bali.",
             f"Bali w = {ui.c3(g['Bali']['w'])}, Malang w = {ui.c3(g['Malang']['w'])}, Yogyakarta w = {ui.c3(g['Yogyakarta']['w'])}; semua p < 0,001. "
             "w = ukuran efek Cohen untuk uji kecocokan.")
    k = X["kw_month_rating"]
    ui.bukti("tidak", "Kruskal-Wallis rating antarbulan", f"Malang {ui.pv(k['Malang']['p'])} · Yogyakarta {ui.pv(k['Yogyakarta']['p'])}",
             "Kepuasan di Malang dan Yogyakarta tidak berbeda antarbulan. Di Bali berbeda, tapi efeknya nyaris nol (ε² = 0,002).")
    ui.fun("Tips", "Mau ke Malang tapi malas ramai? Datang di luar Agustus. Data menunjukkan kepuasannya tetap sama.")
ui.src()
