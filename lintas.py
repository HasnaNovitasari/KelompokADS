import plotly.graph_objects as go
import streamlit as st

import ui

X = ui.extra()
ui.page_head("Malang", "Penjelajah lintas wilayah", "667 orang tidak cukup dengan satu destinasi",
             "Sebagian wisatawan mengulas lebih dari satu wilayah. Dari mereka kita bisa belajar rute yang sering dijalani.")
mu = X["multi"]
ui.kpis([(ui.th(mu["n_multi"]), "pengguna mengulas ≥ 2 wilayah"), (f"{ui.c1(mu['share'])}%", "dari seluruh pengguna"),
         (f"{ui.c1(X['multi_same_month'])}%", "mengulas dua wilayah di bulan yang sama", True), (f"{int(X['multi_gap_median'])} bulan", "median jarak antarwilayah")])
st.write("")
c1, c2 = st.columns([1.1, 1])
with c1:
    cb = X["multi_combo"]
    f = go.Figure(go.Bar(y=list(cb)[::-1], x=list(cb.values())[::-1], orientation="h", marker_color=[ui.GREY, ui.SKY, ui.SKY, ui.BLUE],
                         text=[f"<b>{v}</b> orang" for v in list(cb.values())[::-1]], textposition="outside", cliponaxis=False))
    f.update_layout(title="Kombinasi wilayah yang diulas oleh orang yang sama", xaxis=dict(visible=False, range=[0, 600]), yaxis=dict(showgrid=False), bargap=0.35)
    ui.show(f, 300)
    od = {k: v for k, v in X["multi_order"].items() if k != "sama" and v >= 20}
    f = go.Figure(go.Bar(x=[k.replace(" → ", " →<br>") for k in od], y=list(od.values()), marker_color=ui.NAVY, text=list(od.values()), textposition="outside", cliponaxis=False))
    f.update_layout(title="Wilayah mana yang diulas lebih dulu?", yaxis=dict(title="orang"), xaxis=dict(tickangle=0))
    ui.show(f, 300)
with c2:
    mo, mr = X["multi_origin"], X["multi_rating"]
    ui.bukti("lemah", "Chi-square", f"Penjelajah lebih banyak domestik: {ui.c1(mo['dom_multi'])}% vs {ui.c1(mo['dom_single'])}%",
             "Wisatawan Indonesia lebih sering menjelajah lebih dari satu wilayah.", f"V = {ui.c3(mo['V'])}, {ui.pv(mo['p'])}.")
    ui.bukti("lemah", "Mann-Whitney", f"Penjelajah sedikit lebih kritis: rating {ui.c2(mr['mean_multi'])} vs {ui.c2(mr['mean_single'])}",
             "Bedanya kecil sekali.", f"{ui.pv(mr['p'])}, r = {ui.c3(mr['r'])}.")
    ui.fun("Rute paling populer", "Bali ↔ Yogyakarta: <b>168</b> orang dari Bali lanjut ke Yogyakarta, <b>161</b> orang sebaliknya. "
           "Malang lebih sering jadi tambahan dari Yogyakarta (42) daripada dari Bali (34).")

st.subheader("Sudah pernah ke satu wilayah? Ini pilihan mereka berikutnya")
nx = ui.r2("multi_next")
g = nx.groupby(["from", "to", "Attraction"]).agg(n=("UserId", "nunique"), r=("Rating", "mean")).reset_index()
a1, a2 = st.columns(2)
fr = a1.selectbox("Pernah ke", ui.W, index=0)
to = a2.selectbox("Lalu ke", [w for w in ui.W if w != fr], index=0)
z = g[(g["from"] == fr) & (g.to == to)].sort_values("n", ascending=False).head(8)
tot = nx[(nx["from"] == fr) & (nx.to == to)].UserId.nunique()
f = go.Figure(go.Bar(y=[ui.short(a) for a in z.Attraction][::-1], x=z.n[::-1], orientation="h",
                     marker_color=[ui.BLUE if r >= 4.12 else ui.GOLD for r in z.r[::-1]],
                     text=[f"{n} orang · ★ {ui.c2(r)}" for n, r in zip(z.n[::-1], z.r[::-1])], textposition="outside", cliponaxis=False))
f.update_layout(title=f"{fr} → {to}: {tot} orang · biru = rating ≥ median 4,12, kuning = di bawah", xaxis=dict(visible=False, range=[0, z.n.max() * 1.45]),
                yaxis=dict(showgrid=False))
ui.show(f, 360)
ui.src("Deskriptif: jumlah orang per objek kecil, jadi tidak diuji per objek. Tanpa TripID, urutan ditentukan dari tahun-bulan ulasan.")
