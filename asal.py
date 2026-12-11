import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import ui

d = ui.master()["dedup"]
ui.page_head("Bali", "Asal wisatawan", "Siapa datang ke mana?",
             "Malang lebih banyak didatangi wisatawan lokal, Bali jadi favorit Australia, Yogyakarta menarik Amerika dan Eropa.")
u = d.drop_duplicates(["UserId", "Destination"])
og = (pd.crosstab(u.Destination, u.Origin, normalize="index") * 100).reindex(ui.W)
cols = st.columns(3)
for col, w in zip(cols, ui.W):
    dom = og.loc[w, "Domestik"]
    intl = 100 - dom - og.loc[w].get("Tidak Diketahui", 0)
    if dom >= intl:
        utama, lbl_utama, sub = ui.c1(dom), "wisatawan domestik", f"{ui.c1(intl)}% internasional"
    else:
        utama, lbl_utama, sub = ui.c1(intl), "wisatawan internasional", f"{ui.c1(dom)}% domestik"
    col.markdown(
        f'<div class="dest"><div class="img" style="background-image:url({ui.img64(ui.PHOTO[w])})"><span>{w}</span></div>'
        f'<div class="b"><div style="font-size:30px;font-weight:800;color:{ui.NAVY}">{utama}%</div>{lbl_utama} · '
        f'{sub}</div></div>',
        unsafe_allow_html=True,
    )

st.write("")
order = ["Indonesia", "Asia (non-Indonesia)", "Europe", "America", "Australia & Oceania", "Africa"]
nm = {"Indonesia": "Indonesia", "Asia (non-Indonesia)": "Asia lain", "Europe": "Eropa", "America": "Amerika", "Australia & Oceania": "Australia & Oseania", "Africa": "Afrika"}
pA, gz, gc = ui.r1("pct_A").reindex(order), ui.r2("geo_dest_z").reindex(order), ui.r1("geo_counts").n
zc = gz.z_crit.iloc[0]
c1, c2 = st.columns([1.25, 1])
with c1:
    zz = gz[ui.W].values
    txt = [[(f"<b>{ui.c1(p)}%</b>" if abs(z) > zc else f"{ui.c1(p)}%") for p, z in zip(pr, zr)] for pr, zr in zip(pA[ui.W].values, zz)]
    f = go.Figure(go.Heatmap(z=np.clip(zz, -40, 40), x=ui.W, y=[f"{nm[g]} (n={ui.th(gc[g])})" for g in order], zmid=0, zmin=-40, zmax=40, text=txt,
                             texttemplate="%{text}", textfont=dict(size=14), customdata=zz, xgap=3, ygap=3, colorscale=[[0, ui.GOLD], [0.4, "#FFF6D5"], [0.5, "#fff"], [0.6, ui.SKY2], [1, ui.BLUE]],
                             colorbar=dict(title="z", thickness=10), hovertemplate="%{y} → %{x}<br>%{text} · z = %{customdata:.1f}<extra></extra>"))
    f.update_layout(title="Ke mana tiap kelompok asal pergi (baris = 100%)",
                    xaxis=dict(side="top"), yaxis=dict(autorange="reversed", showgrid=False))
    ui.show(f, 460)
    st.caption("Biru = lebih banyak dari yang diharapkan, kuning = lebih sedikit. Angka tebal lolos uji (|z| > 3,29). Arahkan kursor untuk melihat nilai z.")
with c2:
    ct = ui.r1("chi_tests").set_index("Uji")
    ui.bukti("kuat", "Chi-square + Cramér's V", f"V = {ui.c3(ct.loc['A. Asal geografis × destinasi','Cramers_V'])}: hubungan sedang",
             "Asal wisatawan berkaitan cukup jelas dengan wilayah yang dipilih. Sel yang dicetak tebal adalah kombinasi yang benar-benar menyimpang dari harapan.",
             f"- n = 34.203 (wisatawan unik × wilayah), p < 0,001.\n- Residual terstandar per sel; batas Bonferroni |z| > {ui.c1(zc)}.\n"
             "- Patokan Cramér's V: 0,1 lemah, 0,2 sedang, 0,3 kuat.")
    st.markdown('<div class="spot"><div class="n">Indonesia → Malang</div><div class="d">12,3% wisatawan Indonesia tercatat di Malang (z = +43), padahal kelompok lain paling tinggi 1,9%.</div></div>'
                '<div class="spot"><div class="n">Australia & Oseania → Bali</div><div class="d">98,9% tercatat di Bali (z = +39).</div></div>'
                '<div class="spot"><div class="n">Amerika & Eropa → Yogyakarta</div><div class="d">18,3% dan 11,7% tercatat di Yogyakarta (z = +22 dan +7).</div></div>',
                unsafe_allow_html=True)
mw = ui.extra()["mw_origin"]
c1, c2 = st.columns(2)
with c1:
    ui.bukti("lemah", "Mann-Whitney", f"Domestik sedikit lebih sering puas: {ui.c1(mw['high_dom'])}% vs {ui.c1(mw['high_int'])}%",
             "Bedanya nyata secara statistik, tapi kecil sekali. Asal wisatawan bukan penentu utama kepuasan.",
             f"{ui.pv(mw['p'])}, r = {ui.c3(abs(mw['r']))}. Dalam regresi logistik yang mengendalikan tipe objek: OR domestik = 1,50 (1,36–1,65).")
with c2:
    ui.intinya("Pesan promosinya perlu dibedakan: <b>Malang</b> untuk pasar dalam negeri, <b>Bali</b> untuk Australia, "
               "<b>Yogyakarta</b> untuk Amerika dan Eropa. Ingat, ini komposisi pengguna TripAdvisor, bukan pangsa pasar sebenarnya.")
ui.src("Sumber: dataset utama; unit = wisatawan unik × wilayah.")
