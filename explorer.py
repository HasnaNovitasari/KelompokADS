import streamlit as st

import ui

d = ui.master()["dedup"]
ui.page_head("Malang", "Jelajahi data", "Lihat sendiri datanya", "Filter ulasan, lihat ringkasan per objek, lalu unduh sebagai CSV.")
c1, c2, c3 = st.columns(3)
w = c1.multiselect("Wilayah", ui.W, default=ui.W)
m = c2.multiselect("Gaya perjalanan", ui.MODES, default=ui.MODES, format_func=lambda x: ui.MID[x])
o = c3.multiselect("Asal", sorted(d.Origin.dropna().unique()), default=sorted(d.Origin.dropna().unique()))
r = st.slider("Rating", 1, 5, (1, 5))
q = d[d.Destination.isin(w) & d.VisitMode.isin(m) & d.Origin.isin(o) & d.Rating.between(*r)]
ui.kpis([(ui.th(len(q)), "ulasan"), (ui.th(q.UserId.nunique()), "pengguna"), (ui.c2(q.Rating.mean()) if len(q) else "–", "rata-rata rating"),
         (f"{ui.c1((q.Rating >= 4).mean() * 100)}%" if len(q) else "–", "ulasan puas", True)])
st.write("")
t1, t2 = st.tabs(["Ringkasan per objek", "Data ulasan"])
with t1:
    s = (q.groupby(["Destination", "Attraction", "AttractionType"]).agg(ulasan=("Rating", "size"), pengguna=("UserId", "nunique"), rating=("Rating", "mean"),
                                                                        puas_pct=("Rating", lambda x: (x >= 4).mean() * 100)).reset_index().sort_values("ulasan", ascending=False))
    st.dataframe(s, hide_index=True, width="stretch", column_config={"rating": st.column_config.NumberColumn(format="%.2f"),
                                                                              "puas_pct": st.column_config.ProgressColumn("% puas", min_value=0, max_value=100, format="%.1f%%")})
    st.download_button("Unduh ringkasan (CSV)", s.to_csv(index=False).encode(), "ringkasan_objek.csv", "text/csv")
with t2:
    cols = [c for c in ["UserId", "Destination", "Attraction", "AttractionType", "VisitYear", "VisitMonth", "VisitMode", "Origin", "GeoGroup", "Rating"] if c in q]
    st.dataframe(q[cols].head(5000), hide_index=True, width="stretch")
    st.caption("Menampilkan maksimal 5.000 baris. Unduh untuk data lengkap sesuai filter.")
    st.download_button("Unduh data terfilter (CSV)", q[cols].to_csv(index=False).encode(), "ulasan_terfilter.csv", "text/csv")
