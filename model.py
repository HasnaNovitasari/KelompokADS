import plotly.graph_objects as go
import streamlit as st

import ui

M = ui.meta()
ui.page_head("Yogyakarta", "Model prediksi", "Bisa ditebak nggak, seseorang bakal puas?",
             "Kami latih model untuk menebak apakah sebuah ulasan bernilai 4–5. Hasilnya jujur saja: bisa, tapi terbatas.")
mc = ui.r1("model_compare").query("Data == 'Utama (master_dedup)'")
c1, c2 = st.columns([1.2, 1])
with c1:
    f = go.Figure(go.Bar(y=["Tahu profil wisatawan saja", "Tahu objeknya saja", "Tahu keduanya"], x=mc.CV_AUC.values, orientation="h",
                         marker_color=[ui.GREY, ui.BLUE, ui.BLUE], error_x=dict(type="data", array=mc.CV_AUC_sd.values, color=ui.NAVY),
                         text=[f"<b>{ui.c3(v)}</b>" for v in mc.CV_AUC.values], textposition="inside", insidetextanchor="middle", textfont=dict(color="white", size=15)))
    f.add_vline(x=0.5, line=dict(color=ui.RED, dash="dash"))
    f.add_annotation(x=0.5, y=-0.6, text="0,5 = tebakan acak", showarrow=False, xanchor="left", xshift=4, font=dict(color=ui.RED, size=11))
    f.update_layout(title="Kemampuan menebak rating tinggi (ROC-AUC)", xaxis=dict(range=[0.45, 0.72], title="AUC, validasi silang 5-fold per pengguna"),
                    yaxis=dict(autorange="reversed", showgrid=False), bargap=0.4)
    ui.show(f, 340)
with c2:
    ui.bukti("kuat", "Validasi silang 5-fold per pengguna", "AUC 0,544 → 0,671 → 0,676",
             "Hanya tahu asal dan gaya perjalanan? Hampir sama dengan menebak asal. Begitu tahu objeknya, tebakannya jauh lebih baik.",
             "Pengguna yang sama tidak pernah muncul di data latih dan data uji sekaligus, jadi model tidak bisa 'menyontek'. Selisih 0,127 dari menambahkan objek, hanya 0,005 dari menambahkan profil wisatawan.")
    ui.fun("Kenapa AUC?", "AUC mengukur seberapa sering model memberi skor lebih tinggi pada ulasan puas dibanding ulasan tidak puas. 0,5 = asal tebak, 1 = sempurna.")

st.subheader("Regresi logistik vs KNN")
fm = ui.r1("model_folds").groupby("Model").mean(numeric_only=True)
mets = [("Accuracy", "Accuracy"), ("Balanced_Accuracy", "Balanced<br>accuracy"), ("Recall_Kelas_Rendah", "Menangkap<br>ulasan tidak puas"), ("ROC_AUC", "ROC-AUC"), ("PR_AUC", "PR-AUC")]
c1, c2 = st.columns([1.2, 1])
with c1:
    f = go.Figure()
    for mdl, c in [("Regresi Logistik", ui.BLUE), ("KNN (k=5)", ui.GREY)]:
        f.add_bar(x=[l for _, l in mets], y=[fm.loc[mdl, k] for k, _ in mets], name=mdl, marker_color=c, text=[ui.c3(fm.loc[mdl, k]) for k, _ in mets], textposition="outside")
    f.add_shape(type="line", x0=-0.45, x1=0.45, y0=M["pos_rate"], y1=M["pos_rate"], line=dict(color=ui.RED, dash="dash", width=2))
    f.add_annotation(x=0, y=1.0, text="garis merah: tebak “selalu puas” = 0,791", showarrow=False, xanchor="left", xshift=-40, font=dict(color=ui.RED, size=11))
    f.update_layout(title="Rata-rata 5 fold", barmode="group", yaxis=dict(range=[0, 1.05]), xaxis=dict(tickangle=0), bargap=0.25)
    ui.show(f, 380)
with c2:
    ui.bukti("kuat", "Perbandingan 5-fold", "Regresi logistik menangkap 60% ulasan tidak puas, KNN cuma 15%",
             "Akurasi KNN (74,6%) kelihatan bagus, padahal menebak “semua puas” saja sudah dapat 79,1%. KNN gagal di bagian yang paling penting: mengenali ulasan tidak puas.",
             "Balanced accuracy 0,616 vs 0,527; ROC-AUC 0,663 vs 0,580; PR-AUC 0,877 vs 0,824. Regresi logistik memakai class_weight = balanced. "
             "BIC tidak dipakai karena tidak bisa membandingkan regresi logistik dengan KNN.")
c1, c2 = st.columns([1.1, 1])
with c1:
    rl, rk = ui.r1("roc_lr"), ui.r1("roc_knn")
    f = go.Figure()
    f.add_scatter(x=rl.fpr, y=rl.tpr, mode="lines", name="Regresi logistik (0,663)", line=dict(color=ui.BLUE, width=3))
    f.add_scatter(x=rk.fpr, y=rk.tpr, mode="lines", name="KNN (0,580)", line=dict(color=ui.GREY, width=3))
    f.add_scatter(x=[0, 1], y=[0, 1], mode="lines", name="Acak", line=dict(color=ui.RED, dash="dash", width=1.5))
    f.update_layout(title="Kurva ROC (prediksi out-of-fold)", xaxis=dict(title="False positive rate", range=[0, 1], showgrid=True, gridcolor="#EEF2F7"),
                    yaxis=dict(title="True positive rate", range=[0, 1]))
    ui.show(f, 400)
with c2:
    cm = ui.r1("confusion").set_index("Model").loc["Regresi Logistik"]
    st.markdown("**Confusion matrix regresi logistik** (out-of-fold, 49.208 ulasan)")
    st.markdown(f"""<table style="width:100%;border-collapse:collapse;text-align:center;font-size:14px">
<tr><th></th><th style="padding:8px;background:{ui.NAVY};color:#fff">Ditebak tidak puas</th><th style="padding:8px;background:{ui.NAVY};color:#fff">Ditebak puas</th></tr>
<tr><th style="padding:8px;background:#E3F1FB">Aslinya tidak puas</th><td style="padding:14px;background:#E3F1FB;font-weight:800;font-size:20px">{ui.th(cm.TN)}<div style="font-size:11px;font-weight:500">60% tertangkap</div></td><td style="background:#fff">{ui.th(cm.FP)}</td></tr>
<tr><th style="padding:8px;background:#E3F1FB">Aslinya puas</th><td style="background:#fff">{ui.th(cm.FN)}</td><td style="padding:14px;background:#E3F1FB;font-weight:800;font-size:20px">{ui.th(cm.TP)}<div style="font-size:11px;font-weight:500">63% tertangkap</div></td></tr></table>""",
                unsafe_allow_html=True)
    st.write("")
    ui.intinya("Model ini cocok sebagai <b>penyaring awal</b> untuk menandai objek berisiko, bukan untuk memastikan rating satu orang.")
ui.src()
