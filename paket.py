import plotly.graph_objects as go
import streamlit as st

import ui

ui.page_head("Bali", "Objek yang sering digabung", "Tanah Lot dan Uluwatu, pasangan paling kompak di Bali",
             "Dari wisatawan yang mengulas lebih dari satu objek, kami cari pasangan objek yang muncul bersama lebih sering dari kebetulan.")
rf = ui.r2("rules_fisher")
rf = rf.iloc[[0, 2, 4, 3, 6]].copy()
rf["lbl"] = [ui.short(x).replace(" Temple", "").replace(" Rice Terrace", "").replace(" Waterfall", "").replace(" - Bali", "") for x in rf.Rule]
c1, c2 = st.columns([1.3, 1])
with c1:
    q = rf[::-1]
    f = go.Figure(go.Bar(y=q.lbl, x=q.lift, orientation="h", marker_color=[ui.BLUE if p < 0.05 and l > 1.3 else (ui.SKY if p < 0.05 else ui.GREY) for p, l in zip(q.p, q.lift)],
                         text=[f"lift {ui.c2(l)} · {int(n)} orang · {ui.pv(p)}" for l, n, p in zip(q.lift, q["count"], q.p)], textposition="outside", cliponaxis=False))
    f.add_vline(x=1, line=dict(color=ui.RED, dash="dash"))
    f.update_layout(title="Aturan asosiasi Bali (7.414 wisatawan dengan ≥ 2 objek)", xaxis=dict(range=[0, 3.3], title="Lift (1 = tidak ada keterkaitan)"),
                    yaxis=dict(showgrid=False), bargap=0.3)
    ui.show(f, 380)
with c2:
    ui.bukti("kuat", "Uji Fisher", "Tanah Lot – Uluwatu: lift 1,72, 635 orang",
             "Wisatawan yang mengulas Tanah Lot jauh lebih mungkin juga mengulas Uluwatu dibanding wisatawan lain. Ini bukan kebetulan.",
             "Uji Fisher satu arah pada tabel 2×2 basket: OR = 2,91, p < 0,001. Lift = seberapa sering keduanya muncul bersama dibanding jika saling bebas.")
    ui.bukti("tidak", "Analisis per segmen", "Kuta–Waterbom untuk keluarga tidak terbukti",
             "Secara umum Kuta–Waterbom lolos uji (lift 1,44), tapi di analisis per segmen aturan ini hanya muncul pada wisatawan solo (14 orang). Jadi tidak dipakai sebagai paket keluarga.")
a, b = st.columns(2)
with a:
    ui.card("Malang: belum ada aturan yang valid", ["Hanya 98 wisatawan yang mengulas ≥ 2 objek.", "Tidak ada kombinasi yang mencapai minimal 10 orang, jadi klaim paket Malang belum punya dasar data."])
with b:
    ui.card("Yogyakarta: tidak ada basket", ["Tidak ada pengguna yang mengulas ≥ 2 objek di Yogyakarta.", "Asosiasi antarobjek di Yogyakarta belum bisa dianalisis."])
ui.intinya("Tanpa TripID, kami tidak tahu apakah dua objek dikunjungi dalam satu perjalanan atau berurutan. Yang kami tahu: <b>orang yang sama mengulas keduanya</b>.")
ui.src()
