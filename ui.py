"""Tampilan bersama: palet, CSS, template Plotly, komponen kartu, dan akses hasil analisis."""
from __future__ import annotations

import base64
import json
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

BASE = Path(__file__).parent
R1, R2 = BASE / "results", BASE / "results2"

NAVY, BLUE, SKY, SKY2, GOLD, GREY, RED, TEAL = "#12306A", "#1A5C9E", "#7DBBE8", "#C3DDF2", "#E9B21C", "#B5BFCC", "#D9603B", "#5DADE2"
WC = {"Bali": BLUE, "Malang": GOLD, "Yogyakarta": TEAL}
W = ["Bali", "Malang", "Yogyakarta"]
MODES = ["Couples", "Family", "Friends", "Solo", "Business"]
MID = {"Couples": "Pasangan", "Family": "Keluarga", "Friends": "Teman", "Solo": "Solo", "Business": "Bisnis"}
MC = {"Couples": NAVY, "Family": BLUE, "Friends": SKY, "Solo": GOLD, "Business": GREY}
GRP = ["Star Attraction", "Potential / Hidden Gem", "Needs Improvement", "Lower Priority"]
GID = {"Star Attraction": "Bintang", "Potential / Hidden Gem": "Permata tersembunyi", "Needs Improvement": "Perlu dibenahi", "Lower Priority": "Prioritas rendah"}
GC = {"Star Attraction": BLUE, "Potential / Hidden Gem": TEAL, "Needs Improvement": GOLD, "Lower Priority": GREY}
PHOTO = {"Bali": "bali.jpg", "Malang": "malang.jpg", "Yogyakarta": "jogja.jpg"}
FONT = "Poppins, sans-serif"

# ------------------------------------------------------------------ angka gaya Indonesia
c1 = lambda v: f"{v:.1f}".replace(".", ",")  # noqa: E731
c2 = lambda v: f"{v:.2f}".replace(".", ",")  # noqa: E731
c3 = lambda v: f"{v:.3f}".replace(".", ",")  # noqa: E731
th = lambda v: f"{v:,.0f}".replace(",", ".")  # noqa: E731


def pv(p):
    return "p < 0,001" if p < 0.001 else f"p = {c3(p)}"


def short(a: str) -> str:
    return (a.replace("Kuta Beach - Bali", "Kuta Beach").replace("Sacred Monkey Forest Sanctuary", "Sacred Monkey Forest")
            .replace("Bromo Tengger Semeru National Park", "Bromo Tengger Semeru").replace("Khayangan Reflexology & Massage", "Khayangan Reflexology")
            .replace("Ramayana Ballet at Prambanan", "Ramayana Ballet Prambanan"))


# ------------------------------------------------------------------ data
def ensure_results():
    """Hitung hasil analisis bila folder results/ atau results2/ belum ada (mis. lupa di-upload)."""
    from pipeline import DATA_DIR, TABLES
    if (R1 / "meta.json").exists() and (R2 / "extra.json").exists():
        return
    missing = [f"data/{t}.xlsx" for t in TABLES if not (DATA_DIR / f"{t}.xlsx").exists()]
    if missing:
        st.error("**File dataset tidak ditemukan.** Upload folder `data/` (9 file .xlsx) sejajar dengan `app.py`.\n\n"
                 "File yang hilang: " + ", ".join(f"`{m}`" for m in missing))
        st.stop()
    for script, folder in [("compute_results.py", R1 / "meta.json"), ("extra_analysis.py", R2 / "extra.json")]:
        if folder.exists():
            continue
        with st.spinner(f"Menghitung hasil analisis ({script}), sekitar 3–5 menit…"):
            proc = subprocess.run([sys.executable, str(BASE / script)], cwd=BASE, capture_output=True, text=True)
        if proc.returncode != 0:
            st.error(f"Gagal menjalankan `{script}`. Upload folder `results/` dan `results2/` dari zip ke repository.")
            st.code((proc.stderr or proc.stdout)[-3000:])
            st.stop()
    st.cache_data.clear()


@st.cache_data(show_spinner="Menyiapkan data ulasan…")
def master():
    from pipeline import build_master
    return build_master()


@st.cache_data(show_spinner=False)
def r1(name):
    return pd.read_parquet(R1 / f"{name}.parquet")


@st.cache_data(show_spinner=False)
def r2(name):
    return pd.read_parquet(R2 / f"{name}.parquet")


@st.cache_data(show_spinner=False)
def meta():
    return json.loads((R1 / "meta.json").read_text())


@st.cache_data(show_spinner=False)
def extra():
    return json.loads((R2 / "extra.json").read_text())


@lru_cache(maxsize=8)
def img64(name: str) -> str:
    return "data:image/jpeg;base64," + base64.b64encode((BASE / "assets" / name).read_bytes()).decode()


# ------------------------------------------------------------------ Plotly
_tpl = go.layout.Template()
_tpl.layout = go.Layout(
    font=dict(family=FONT, size=12.5, color=NAVY), paper_bgcolor="white", plot_bgcolor="white", separators=",.",
    title=dict(font=dict(size=15, color=NAVY), x=0, xanchor="left", xref="container", y=0.97, yanchor="top", pad=dict(l=6)),
    margin=dict(l=10, r=10, t=60, b=10), colorway=[BLUE, GOLD, TEAL, SKY, GREY],
    xaxis=dict(showgrid=False, zeroline=False, linecolor="#B9C6D6", ticks="", title=dict(font=dict(size=12, color="#4A5F80"))),
    yaxis=dict(gridcolor="#EEF2F7", zeroline=False, ticks="", title=dict(font=dict(size=12, color="#4A5F80"))),
    legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, font=dict(size=11.5), bgcolor="rgba(0,0,0,0)", title=dict(text="")),
    hoverlabel=dict(bgcolor="white", bordercolor="#C3DDF2", font=dict(family=FONT, size=12, color=NAVY)))
pio.templates["its"] = _tpl
pio.templates.default = "plotly_white+its"
CFG = {"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"], "toImageButtonOptions": {"format": "png", "scale": 2}}


def show(fig, height=None):
    if height:
        fig.update_layout(height=height)
    st.plotly_chart(fig, width="stretch", config=CFG, theme=None)


# ------------------------------------------------------------------ CSS
CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stMarkdown, .stText, button, input, select, textarea {{font-family: 'Poppins', sans-serif !important;}}
[data-testid="stAppViewContainer"] {{background:#F3F7FC;}}
.block-container {{padding-top:1.6rem; max-width:1250px;}}
[data-testid="stSidebar"] {{background:linear-gradient(180deg,#0B2A63 0%,#12306A 60%,#1A3F7E 100%);}}
[data-testid="stSidebar"] * {{color:#E6EEF8;}}
[data-testid="stSidebarNav"] a span {{font-size:14px;}}
[data-testid="stSidebarNav"] [data-testid="stNavSectionHeader"], [data-testid="stSidebarNav"] header {{color:#FFD84D !important; font-weight:700; letter-spacing:.06em;}}
[data-testid="stSidebarNav"] a[aria-current="page"] {{background:rgba(255,216,77,.16); border-left:3px solid #FFD84D;}}
h1,h2,h3 {{color:{NAVY}; font-weight:700;}}
.hero {{position:relative; border-radius:22px; overflow:hidden; height:330px; display:flex; margin-bottom:18px; box-shadow:0 10px 30px rgba(18,48,106,.18);}}
.hero .ph {{flex:1; background-size:cover; background-position:center; position:relative;}}
.hero .ph span {{position:absolute; bottom:14px; right:16px; color:#fff; font-weight:700; font-size:15px; text-shadow:0 2px 6px rgba(0,0,0,.6);}}
.hero .ov {{position:absolute; inset:0; background:linear-gradient(90deg,rgba(11,42,99,.96) 0%,rgba(11,42,99,.86) 45%,rgba(11,42,99,.15) 100%); padding:34px 38px; color:#fff;}}
.hero .ov .k {{color:#FFD84D; font-weight:700; font-size:13px; letter-spacing:.08em; text-transform:uppercase;}}
.hero .ov h1 {{color:#fff; font-size:34px; line-height:1.18; margin:8px 0 10px; max-width:640px;}}
.hero .ov p {{color:#D6E8FA; font-size:15px; max-width:560px; margin:0;}}
.ph-head {{position:relative; border-radius:18px; overflow:hidden; padding:26px 30px; margin-bottom:16px; color:#fff; background-size:cover; background-position:center; box-shadow:0 8px 24px rgba(18,48,106,.15);}}
.ph-head .k {{color:#FFD84D; font-weight:700; font-size:12px; letter-spacing:.08em; text-transform:uppercase;}}
.ph-head h2 {{color:#fff; font-size:27px; margin:4px 0 6px; line-height:1.2;}}
.ph-head p {{color:#E2EEFA; margin:0; font-size:14.5px; max-width:820px;}}
.kpi {{background:#fff; border-radius:16px; padding:16px 18px; border:1px solid #DCE8F5; box-shadow:0 4px 14px rgba(18,48,106,.06); height:100%;}}
.kpi .v {{font-size:30px; font-weight:800; color:{NAVY}; line-height:1.1;}}
.kpi .l {{font-size:13px; color:#4A5F80;}}
.kpi.y {{background:#FFF7DB; border-color:#F2D57A;}} .kpi.y .v {{color:#9A6B00;}}
.intinya {{background:{NAVY}; color:#fff; border-radius:16px; padding:16px 20px 16px 62px; position:relative; margin:8px 0 14px; font-size:15px; line-height:1.55;}}
.intinya::before {{content:"!"; position:absolute; left:18px; top:16px; width:30px; height:30px; border-radius:50%; background:#FFD84D; color:{NAVY}; font-weight:800; display:flex; align-items:center; justify-content:center;}}
.intinya b {{color:#FFD84D;}}
.tst {{background:#fff; border:1px solid #DCE8F5; border-left:6px solid; border-radius:12px; padding:12px 16px; margin:6px 0 10px;}}
.tst.kuat {{border-left-color:{NAVY};}} .tst.lemah {{border-left-color:{GOLD};}} .tst.tidak {{border-left-color:{RED};}}
.tst .h {{display:flex; justify-content:space-between; align-items:center; gap:10px; font-size:12px; font-weight:700; color:{BLUE}; text-transform:uppercase; letter-spacing:.04em;}}
.bdg {{font-size:11px; font-weight:700; border-radius:999px; padding:3px 10px; white-space:nowrap; text-transform:uppercase;}}
.bdg.kuat {{background:{NAVY}; color:#FFD84D;}} .bdg.lemah {{background:#FFE68C; color:{NAVY};}} .bdg.tidak {{background:#FBE1D6; color:#9E3415;}}
.tst .s {{font-weight:600; color:{NAVY}; font-size:14px; margin-top:4px;}}
.tst .m {{color:#33507F; font-size:14px; margin-top:2px; line-height:1.5;}}
.fun {{background:linear-gradient(135deg,#FFF7DB,#FFFFFF); border:1px dashed #E9B21C; border-radius:14px; padding:14px 18px; font-size:14.5px; color:{NAVY}; margin:8px 0 12px;}}
.fun b.t {{color:#9A6B00; letter-spacing:.04em; font-size:12px; text-transform:uppercase; display:block; margin-bottom:2px;}}
.card {{background:#fff; border-radius:16px; border:1px solid #DCE8F5; padding:16px 18px; box-shadow:0 4px 14px rgba(18,48,106,.05); height:100%;}}
.card h4 {{margin:0 0 6px; color:{NAVY}; font-size:16px;}}
.card ul {{margin:0; padding-left:18px;}} .card li {{margin-bottom:5px; font-size:14px; line-height:1.45;}}
.dest {{border-radius:16px; overflow:hidden; background:#fff; border:1px solid #DCE8F5; box-shadow:0 4px 14px rgba(18,48,106,.06); height:100%;}}
.dest .img {{height:130px; background-size:cover; background-position:center; position:relative;}}
.dest .img span {{position:absolute; left:14px; bottom:10px; color:#fff; font-size:22px; font-weight:800; text-shadow:0 2px 8px rgba(0,0,0,.55);}}
.dest .b {{padding:12px 16px; font-size:14px; color:#24406E; line-height:1.5;}}
.chip {{display:inline-block; background:#E3F1FB; color:{BLUE}; border-radius:999px; padding:3px 11px; font-size:12px; font-weight:600; margin:2px 4px 2px 0;}}
.chip.y {{background:#FFF3C4; color:#9A6B00;}} .chip.r {{background:#FBE1D6; color:#9E3415;}} .chip.g {{background:#EEF2F7; color:#5A6B85;}}
.spot {{background:#fff; border:1px solid #DCE8F5; border-radius:12px; padding:10px 14px; margin-bottom:8px;}}
.spot .n {{font-weight:700; color:{NAVY}; font-size:15px;}} .spot .d {{font-size:13px; color:#4A5F80;}}
.stars {{color:#E9B21C; font-weight:700;}}
.src {{font-size:12px; color:#6B7E99; margin-top:-4px;}}
div[data-testid="stExpander"] details {{background:#fff; border-radius:12px; border:1px solid #DCE8F5;}}
</style>
"""


def css():
    st.markdown(CSS, unsafe_allow_html=True)


# ------------------------------------------------------------------ komponen
def page_head(dest: str, kicker: str, title: str, sub: str):
    st.markdown(f'<div class="ph-head" style="background-image:linear-gradient(90deg,rgba(11,42,99,.94),rgba(11,42,99,.72) 60%,rgba(11,42,99,.35)),'
                f'url({img64(PHOTO[dest])})"><div class="k">{kicker}</div><h2>{title}</h2><p>{sub}</p></div>', unsafe_allow_html=True)


def kpis(items):
    cols = st.columns(len(items))
    for col, it in zip(cols, items):
        v, l = it[0], it[1]
        y = len(it) > 2 and it[2]
        col.markdown(f'<div class="kpi{" y" if y else ""}"><div class="v">{v}</div><div class="l">{l}</div></div>', unsafe_allow_html=True)


def intinya(text):
    st.markdown(f'<div class="intinya">{text}</div>', unsafe_allow_html=True)


LABEL = {"kuat": "Terbukti", "lemah": "Terbukti, efeknya kecil", "tidak": "Tidak terbukti"}


def bukti(level: str, nama: str, ringkas: str, gampang: str, detail: str | None = None):
    """Kotak hasil uji: label + bahasa gampang; detail statistik di expander."""
    st.markdown(f'<div class="tst {level}"><div class="h"><span>{nama}</span><span class="bdg {level}">{LABEL[level]}</span></div>'
                f'<div class="s">{ringkas}</div><div class="m">{gampang}</div></div>', unsafe_allow_html=True)
    if detail:
        with st.expander("Detail statistik"):
            st.markdown(detail)


def fun(title, text):
    st.markdown(f'<div class="fun"><b class="t">{title}</b>{text}</div>', unsafe_allow_html=True)


def card(title, items, extra=""):
    lis = "".join(f"<li>{i}</li>" for i in items)
    st.markdown(f'<div class="card"><h4>{title}</h4><ul>{lis}</ul>{extra}</div>', unsafe_allow_html=True)


def src(text="Sumber: ulasan TripAdvisor 2013–2022, dataset utama 49.208 ulasan."):
    st.markdown(f'<div class="src">{text}</div>', unsafe_allow_html=True)


def stars(v):
    return f'<span class="stars">★ {c2(v)}</span>'
