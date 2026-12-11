import numpy as np
import plotly.graph_objects as go
import streamlit as st

import ui

dest, M = ui.r2("dest_sig"), ui.meta()
mp, mr = M["median_pop"], M["median_rating"]
ui.page_head("Bali", "Objek wisata", "Ramai belum tentu memuaskan",
             "Setiap titik adalah satu objek. Makin ke kanan makin sering diulas, makin ke atas makin memuaskan.")
pick = st.segmented_control("Tampilkan wilayah", ui.W, selection_mode="multi", default=ui.W)
sel = pick or ui.W
z = dest[dest.Destination.isin(sel)].copy()

# Hitung median dinamis berdasarkan wilayah yang dipilih
mp = z["n_review"].median()
mr = z["rating_mean"].median()

# Update kategori kuadran secara dinamis sesuai median wilayah terpilih
z["Dyn_Group"] = np.where(
    (z.n_review >= mp) & (z.rating_mean >= mr), "Star Attraction",
    np.where((z.n_review < mp) & (z.rating_mean >= mr), "Potential / Hidden Gem",
    np.where((z.n_review >= mp) & (z.rating_mean < mr), "Needs Improvement", "Lower Priority"))
)

lab = {"Waterbom Bali", "Sacred Monkey Forest Sanctuary", "Kuta Beach - Bali", "Yogyakarta Palace", "Mount Semeru Volcano", "Malang City Square", "Jomblang Cave", "Seminyak Beach", "Bromo Tengger Semeru National Park", "Malioboro Road", "Merapi Volcano"}
f = go.Figure()
for g in ui.GRP:
    q = z[z.Dyn_Group == g]
    f.add_scatter(x=q.n_review, y=q.rating_mean, mode="markers+text", name=ui.GID[g], cliponaxis=False, marker=dict(size=np.sqrt(q.n_user) * 0.35 + 8, color=ui.GC[g], opacity=0.88, line=dict(color="white", width=1)), text=[ui.short(a) if a in lab else "" for a in q.Attraction], textposition="top center", textfont=dict(size=11), customdata=np.c_[q.Attraction, q.Destination, q.n_user], hovertemplate="<b>%{customdata[0]}</b> (%{customdata[1]})<br>%{x:,} ulasan · rating %{y:.2f}<br>%{customdata[2]:,} pengguna unik<extra></extra>")
f.add_vline(x=mp, line=dict(color="#7A8AA3", dash="dot"))
f.add_hline(y=mr, line=dict(color="#7A8AA3", dash="dot"))
for x_, y_, t_, c_, xa in [(20, 4.9, "Hidden Gems", ui.TEAL, "left"), (24000, 4.9, "Star Attraction", ui.BLUE, "right"), (20, 3.3, "Lower Priority", "#8A96A8", "left"), (24000, 3.3, "Needs Improvement", "#B07F00", "right")]:
    f.add_annotation(x=np.log10(x_), y=y_, text=f"<b>{t_}</b>", showarrow=False, xanchor=xa, font=dict(size=10.5, color=c_))
f.update_layout(title=f"{len(z)} objek wisata · garis titik = median ({ui.c1(mp)} ulasan; rating {ui.c2(mr)}) · ukuran = pengguna unik", xaxis=dict(type="log", title="Jumlah ulasan (skala log)", range=[np.log10(17), np.log10(26000)], tickvals=[30, 100, 300, 1000, 3000, 10000], ticktext=["30", "100", "300", "1.000", "3.000", "10.000"]), yaxis=dict(title="Rata-rata rating", range=[3.25, 4.97]))
ui.show(f, 520)
ni = dest[dest.Performance_Group == "Needs Improvement"]
c1, c2 = st.columns(2)
with c1:
    ui.bukti("kuat", "Interval kepercayaan 95% vs median", "Ketujuh objek “ramai tapi kurang memuaskan” memang di bawah median",
             f"Kuta Beach, Seminyak, Tegenungan, Sanur, Yogyakarta Palace, Malioboro, dan Merapi. Bersama-sama mereka menampung {ui.th(ni.n_review.sum())} ulasan, "
             "atau sekitar 28% dari seluruh data. Lebih dari seperempat pengalaman wisatawan terjadi di objek yang belum memuaskan.",
             "Sebuah objek kami sebut berbeda nyata dari median (4,12) jika selang kepercayaan 95% rata-rata rating-nya tidak memuat angka 4,12. "
             "Contoh: Kuta Beach 3,36–3,46; Yogyakarta Palace 3,42–3,58.")
with c2:
    ui.bukti("kuat", "Interval kepercayaan 95% vs median", "Delapan objek bintang semuanya terbukti di atas median",
             "Waterbom Bali (4,65 dari 6.079 ulasan) dan Sacred Monkey Forest (4,27 dari 12.369 ulasan) membuktikan objek bisa ramai sekaligus memuaskan.")

st.subheader("Permata tersembunyi: mana yang benar-benar terbukti?")
dd = dest.sort_values("rating_mean")
col = {"di atas (signifikan)": ui.BLUE, "di bawah (signifikan)": ui.RED, "tidak berbeda nyata": ui.GREY}
nm = {"di atas (signifikan)": "Di atas median", "di bawah (signifikan)": "Di bawah median", "tidak berbeda nyata": "Tidak berbeda nyata"}
cat = [f"{ui.short(a)} ({w[:4]}., n={ui.th(n)})" for a, w, n in zip(dd.Attraction, dd.Destination, dd.n_review)]
dd = dd.assign(lbl=cat)
c1, c2 = st.columns([1.25, 1])
with c1:
    f = go.Figure()
    for k, c in col.items():
        q = dd[dd.vs_median == k]
        f.add_scatter(x=q.rating_mean, y=q.lbl, mode="markers", name=nm[k], marker=dict(size=8, color=c),
                      error_x=dict(type="data", symmetric=False, array=q.ci95_high - q.rating_mean, arrayminus=q.rating_mean - q.ci95_low, color=c, thickness=2, width=3),
                      hovertemplate="%{y}<br>rating %{x:.2f}<extra></extra>")
    f.add_vline(x=mr, line=dict(color=ui.NAVY, dash="dot"))
    f.update_layout(title="Rating rata-rata ± CI 95%", xaxis=dict(title="Rating", range=[3.3, 4.95], showgrid=True, gridcolor="#EEF2F7"),
                    yaxis=dict(categoryorder="array", categoryarray=list(dd.lbl), tickfont=dict(size=10), showgrid=False), legend=dict(orientation="h", y=1.0, x=0, yanchor="bottom"), margin=dict(t=80))
    ui.show(f, 640)
with c2:
    hg = dest[dest.Performance_Group == "Potential / Hidden Gem"].sort_values("rating_mean", ascending=False)
    for _, r in hg.iterrows():
        ok = r.vs_median.startswith("di atas")
        st.markdown(f'<div class="spot"><div class="n">{ui.short(r.Attraction)} {ui.stars(r.rating_mean)}</div><div class="d">{r.Destination} · {r.n_review} ulasan · '
                    f'CI {ui.c2(r.ci95_low)}–{ui.c2(r.ci95_high)} <span class="chip {"" if ok else "g"}">{"terbukti unggul" if ok else "belum terbukti"}</span></div></div>',
                    unsafe_allow_html=True)
    ui.intinya("Hanya <b>Mount Semeru, Jomblang Cave, dan Khayangan</b> yang terbukti lebih baik dari rata-rata. Sempu, Jodipan, Ramayana Ballet, dan Sewu "
               "rating-nya bagus, tapi ulasannya masih terlalu sedikit untuk disebut unggul.")
ui.src()
