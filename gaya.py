import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import ui

d = ui.master()["dedup"]
ui.page_head("Yogyakarta", "Gaya perjalanan", "Pasangan ke Bali, rombongan teman ke Malang dan Jogja",
             "Gaya perjalanan membentuk pilihan objek, tapi tidak semua pola yang terlihat di grafik lolos uji.")
vm = (pd.crosstab(d.Destination, d.VisitMode, normalize="index") * 100).reindex(ui.W)
c1, c2 = st.columns([1.25, 1])
with c1:
    f = go.Figure()
    for m in ui.MODES:
        f.add_bar(y=ui.W, x=vm[m], name=ui.MID[m], orientation="h", marker=dict(color=ui.MC[m], line=dict(color="white", width=1)),
                  text=[f"{ui.c1(v)}%" if v >= 6 else "" for v in vm[m]], textposition="inside", insidetextanchor="middle",
                  textfont=dict(color="white" if m in ("Couples", "Family") else ui.NAVY), hovertemplate=f"%{{y}} · {ui.MID[m]}: %{{x:.1f}}%<extra></extra>")
    f.update_layout(barmode="stack", title="Komposisi gaya perjalanan per wilayah (% ulasan)", xaxis=dict(range=[0, 100]),
                    yaxis=dict(autorange="reversed", showgrid=False), legend=dict(traceorder="normal"), bargap=0.35)
    ui.show(f, 330)
with c2:
    ct = ui.r1("chi_tests").set_index("Uji")
    ui.bukti("lemah", "Chi-square", "Wilayah × gaya perjalanan: V = 0,121", "Ada perbedaan, tapi lemah.")
    ui.bukti("lemah", "Chi-square", f"Asal × gaya perjalanan: V = {ui.c3(ct.loc['B. Asal geografis × jenis perjalanan (semua)','Cramers_V'])}",
             "Eropa 54% datang berpasangan, Australia 40% bersama keluarga, Indonesia 28% bersama teman. Tapi asal saja tidak cukup untuk menebak gaya perjalanan.",
             "Angka V = 0,112 yang pernah muncul di slide versi lama adalah gaya perjalanan × domestik/internasional, bukan wilayah × gaya perjalanan.")

st.subheader("Objek mana yang condong ke gaya perjalanan tertentu?")
w = st.segmented_control("Pilih wilayah", ui.W, default="Bali")
aff = ui.r2("aff_sig")
a = aff[aff.Destination == (w or "Bali")]
cols = [m for m in ui.MODES if m in set(a.VisitMode)]
P = lambda v: a.pivot(index="Attraction", columns="VisitMode", values=v)[cols]  # noqa: E731
pv_, zs, ns, sg = P("Affinity"), P("z"), P("n"), P("sig")
idx = sorted(pv_.index, reverse=True)
pv_, zs, ns, sg = pv_.loc[idx], zs.loc[idx], ns.loc[idx], sg.loc[idx]
txt = [[ui.c2(v) if v == v else "" for v in rv] for rv in pv_.values]
zz = np.where(sg.values.astype(bool), np.clip(zs.values, -12, 12), 0)
c1, c2 = st.columns([1.3, 1])
with c1:
    f = go.Figure(go.Heatmap(z=zz, x=[ui.MID[c] for c in cols], y=[ui.short(i) for i in idx], zmid=0, zmin=-12, zmax=12, text=txt,
                             xgap=2, ygap=2, showscale=False, colorscale=[[0, ui.GOLD], [0.42, "#FFF6D5"], [0.5, "#fff"], [0.58, ui.SKY2], [1, ui.BLUE]],
                             customdata=np.dstack([ns.values, zs.values]), hovertemplate="%{y} · %{x}<br>affinity %{text}<br>n = %{customdata[0]} · z = %{customdata[1]:.1f}<extra></extra>"))
    xs, ys = [ui.MID[c] for c in cols], [ui.short(i) for i in idx]
    for i, (rv, rs, rz) in enumerate(zip(pv_.values, sg.values, zs.values)):
        for j, (v, sgf, z) in enumerate(zip(rv, rs, rz)):
            if v == v:
                f.add_annotation(x=xs[j], y=ys[i], text=f"<b>{ui.c2(v)}</b>" if sgf else ui.c2(v), showarrow=False,
                                 font=dict(size=12, color=("white" if sgf and abs(z) > 7 else (ui.NAVY if sgf else "#A3ADBB"))))
    f.update_layout(title=f"Affinity Index {w or 'Bali'} · hanya sel yang lolos uji yang diwarnai", xaxis=dict(side="top"), yaxis=dict(showgrid=False))
    ui.show(f, 480)
with c2:
    st.markdown("**Cara baca:** angka 2 artinya proporsi gaya perjalanan itu di objek tersebut dua kali rata-rata wilayahnya. Sel abu-abu tidak lolos uji, jadi anggap saja tidak ada kecenderungan.")
    s = a[a.sig & (a.Affinity > 1)].sort_values("z", ascending=False)
    for _, r in s.head(6).iterrows():
        st.markdown(f'<div class="spot"><div class="n">{ui.short(r.Attraction)} × {ui.MID[r.VisitMode]}</div>'
                    f'<div class="d">affinity {ui.c2(r.Affinity)} · {int(r.n)} orang · z = {ui.c1(r.z)}</div></div>', unsafe_allow_html=True)
    if (w or "Bali") == "Bali":
        ui.bukti("kuat", "Residual terstandar (Bonferroni)", "Waterbom × Keluarga paling menonjol", "Proporsi keluarga di Waterbom dua kali rata-rata Bali (z = +56,6).")
    else:
        ui.bukti("tidak", "Residual terstandar (Bonferroni)", "Sempu × Teman, Jomblang × Teman, Sewu × Pasangan tidak lolos",
                 "Angka affinity-nya tinggi, tapi sampelnya kecil sehingga bisa saja kebetulan.",
                 "Batas |z| = 3,29 untuk 50 sel (α = 0,05 dibagi jumlah sel). Unit: pasangan wisatawan × objek.")
ui.src("Sumber: dataset utama; unit = pasangan wisatawan × objek.")
