"""Analisis tambahan untuk deck final: uji beda rating, efek ukuran, signifikansi sel, wisatawan lintas wilayah,
odds ratio ber-CI, dan bahan rekomendasi wisata. Semua dihitung dari dataset utama (master_dedup, 49.208 ulasan)."""
import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

sys.path.insert(0, str(Path(__file__).parent))
from pipeline import build_master  # noqa: E402

OUT = Path(__file__).parent / "results2"
OUT.mkdir(exist_ok=True)
W = ["Bali", "Malang", "Yogyakarta"]
RES = {}
d = build_master()["dedup"].copy()
d["HighRating"] = (d["Rating"] >= 4).astype(int)


def save(name, df):
    df.to_parquet(OUT / f"{name}.parquet")


def eps2_kw(H, n):
    return H / ((n * n - 1) / (n + 1))


def dunn_holm(df, val, grp):
    """Uji Dunn (koreksi ties) + koreksi Holm."""
    x = df[[val, grp]].dropna().copy()
    x["r"] = x[val].rank()
    n = len(x)
    ties = x[val].value_counts().values
    tcorr = (ties ** 3 - ties).sum() / (12 * (n - 1))
    g = x.groupby(grp)["r"].agg(["mean", "size"])
    rows = []
    for a, b in combinations(g.index, 2):
        se = np.sqrt((n * (n + 1) / 12 - tcorr) * (1 / g.loc[a, "size"] + 1 / g.loc[b, "size"]))
        z = (g.loc[a, "mean"] - g.loc[b, "mean"]) / se
        rows.append({"A": a, "B": b, "z": z, "p": 2 * stats.norm.sf(abs(z))})
    r = pd.DataFrame(rows).sort_values("p").reset_index(drop=True)
    m = len(r)
    adj, run = [], 0
    for i, p in enumerate(r["p"]):
        run = max(run, min(1, (m - i) * p))
        adj.append(run)
    r["p_holm"] = adj
    return r


# ---------------------------------------------------------------- 1. beda rating antardestinasi
ud = d.groupby(["UserId", "Destination"], as_index=False)["Rating"].mean()  # unit: pengguna × destinasi
H, p = stats.kruskal(*[ud.loc[ud.Destination == w, "Rating"] for w in W])
RES["kw_dest_user"] = {"H": H, "p": p, "eps2": eps2_kw(H, len(ud)), "n": len(ud),
                       "median": {w: float(ud.loc[ud.Destination == w, "Rating"].median()) for w in W},
                       "mean": {w: float(ud.loc[ud.Destination == w, "Rating"].mean()) for w in W}}
H2, p2 = stats.kruskal(*[d.loc[d.Destination == w, "Rating"] for w in W])
RES["kw_dest_review"] = {"H": H2, "p": p2, "eps2": eps2_kw(H2, len(d)), "n": len(d)}
save("dunn_dest", dunn_holm(ud, "Rating", "Destination"))
# proporsi rating tinggi per destinasi (lebih mudah dibaca)
RES["high_by_dest"] = (d.groupby("Destination").HighRating.mean() * 100).to_dict()

# ---------------------------------------------------------------- 2. faktor mana yang paling membedakan rating (ε²)
eff = []
for col, lab in [("Attraction", "Objek wisata (30)"), ("AttractionType", "Tipe objek"), ("Destination", "Destinasi"),
                 ("VisitMode", "Jenis perjalanan"), ("GeoGroup", "Asal geografis"), ("VisitMonth", "Bulan kunjungan")]:
    x = d[[col, "Rating"]].dropna()
    x = x[x[col] != "Tidak diketahui"] if x[col].dtype == object else x
    gs = [g["Rating"].values for _, g in x.groupby(col)]
    Hh, pp = stats.kruskal(*gs)
    eff.append({"Faktor": lab, "k": len(gs), "H": Hh, "p": pp, "eps2": eps2_kw(Hh, len(x)), "n": len(x)})
save("eff_rating", pd.DataFrame(eff).sort_values("eps2", ascending=False))
# rating × asal domestik/internasional
dm, it = d.loc[d.Origin == "Domestik", "Rating"], d.loc[d.Origin == "Internasional", "Rating"]
U, pu = stats.mannwhitneyu(dm, it)
RES["mw_origin"] = {"U": U, "p": pu, "r": 1 - 2 * U / (len(dm) * len(it)), "mean_dom": dm.mean(), "mean_int": it.mean(),
                    "high_dom": (dm >= 4).mean() * 100, "high_int": (it >= 4).mean() * 100}

# ---------------------------------------------------------------- 3. objek vs median rating keseluruhan (CI)
dest = pd.read_parquet(Path(__file__).parent / "results" / "dest.parquet")
med = float(dest.rating_mean.median())
dest["vs_median"] = np.where(dest.ci95_low > med, "di atas (signifikan)", np.where(dest.ci95_high < med, "di bawah (signifikan)", "tidak berbeda nyata"))
save("dest_sig", dest)
RES["median_rating"] = med

# ---------------------------------------------------------------- 4. pola bulanan
tb = pd.crosstab(d.VisitMonth, d.Destination)
c, pm, dof, _ = stats.chi2_contingency(tb)
RES["chi_month_dest"] = {"chi2": c, "p": pm, "dof": dof, "V": np.sqrt(c / (tb.values.sum() * (min(tb.shape) - 1)))}
mk = {}
for w in W:
    x = d[d.Destination == w]
    Hm, pmm = stats.kruskal(*[g.Rating.values for _, g in x.groupby("VisitMonth")])
    mk[w] = {"H": Hm, "p": pmm, "eps2": eps2_kw(Hm, len(x))}
RES["kw_month_rating"] = mk

# ---------------------------------------------------------------- 5. residual terstandar (sel signifikan)


def adj_resid(tab):
    tab = tab.astype(float)
    n = tab.values.sum()
    r, c_ = tab.sum(1).values[:, None], tab.sum(0).values[None, :]
    e = r * c_ / n
    z = (tab.values - e) / np.sqrt(e * (1 - r / n) * (1 - c_ / n))
    return pd.DataFrame(z, index=tab.index, columns=tab.columns)


def zcrit(m, alpha=0.05):
    return stats.norm.isf(alpha / (2 * m))


ua = d.drop_duplicates(["UserId", "Attraction"])
affs = []
for w in W:
    t = pd.crosstab(ua.loc[ua.Destination == w, "Attraction"], ua.loc[ua.Destination == w, "VisitMode"])
    z = adj_resid(t)
    aff = (t.div(t.sum(1), axis=0)).div(t.sum(0) / t.values.sum(), axis=1)
    zc = zcrit(t.size)
    for a in t.index:
        for m in t.columns:
            affs.append({"Destination": w, "Attraction": a, "VisitMode": m, "n": int(t.loc[a, m]), "Affinity": aff.loc[a, m],
                         "z": z.loc[a, m], "sig": abs(z.loc[a, m]) > zc, "z_crit": zc})
save("aff_sig", pd.DataFrame(affs))
uw = d.drop_duplicates(["UserId", "Destination"])
uw = uw[uw.GeoGroup != "Tidak diketahui"]
tg = pd.crosstab(uw.GeoGroup, uw.Destination)
zg = adj_resid(tg)
save("geo_dest_z", zg.assign(z_crit=zcrit(tg.size)))

# ---------------------------------------------------------------- 6. uji Fisher untuk aturan asosiasi Bali
bali = d[d.Destination == "Bali"]
bs = bali.groupby("UserId")["Attraction"].apply(set)
bs = bs[bs.apply(len) >= 2]
rv = pd.read_parquet(Path(__file__).parent / "results" / "rules_valid.parquet")
fr = []
seen = set()
for _, r in rv.iterrows():
    A, B = set(r.Antecedents.split(", ")), set(r.Consequents.split(", "))
    key = frozenset(A | B)
    if key in seen:
        continue
    seen.add(key)
    a = bs.apply(lambda s: A <= s)
    b = bs.apply(lambda s: B <= s)
    tab = [[(a & b).sum(), (a & ~b).sum()], [(~a & b).sum(), (~a & ~b).sum()]]
    orr, pf = stats.fisher_exact(tab, alternative="greater")
    fr.append({"Rule": f"{r.Antecedents} → {r.Consequents}", "count": int(r["count"]), "lift": r.lift, "confidence": r.confidence,
               "support": r.support, "OR": orr, "p": pf})
save("rules_fisher", pd.DataFrame(fr))

# ---------------------------------------------------------------- 7. odds ratio ber-CI (fitur model klasifikasi)
m = d.copy()
f = ("HighRating ~ C(Destination, Treatment('Bali')) + C(VisitMode, Treatment('Couples')) + C(Origin, Treatment('Internasional'))"
     " + C(AttractionType, Treatment('Nature & Wildlife Areas')) + C(VisitQuarter, Treatment('Q3'))")
fit = smf.logit(f, m).fit(disp=0, maxiter=300, cov_type="cluster", cov_kwds={"groups": m["UserId"]})
ci = np.exp(fit.conf_int())
orr = pd.DataFrame({"OR": np.exp(fit.params), "lo": ci[0], "hi": ci[1], "p": fit.pvalues})
orr = orr.drop(index="Intercept")
orr.index = (orr.index.str.replace(r"C\((\w+), Treatment\('[^']+'\)\)\[T\.", r"\1: ", regex=True).str.rstrip("]"))
n_type = d.groupby("AttractionType").Attraction.nunique()
orr["n_objek"] = [n_type.get(i.split(": ", 1)[1], np.nan) if i.startswith("AttractionType") else np.nan for i in orr.index]
orr["n_ulasan"] = [int((d[i.split(": ")[0]] == i.split(": ", 1)[1]).sum()) for i in orr.index]
save("or_ci", orr.reset_index(names="Fitur"))
null = smf.logit("HighRating ~ 1", m).fit(disp=0)
RES["or_model"] = {"llr": 2 * (fit.llf - null.llf), "df": int(fit.df_model), "p": stats.chi2.sf(2 * (fit.llf - null.llf), fit.df_model),
                   "mcfadden": 1 - fit.llf / null.llf, "n": int(fit.nobs)}

# ---------------------------------------------------------------- 8. wisatawan lintas wilayah
d["ym"] = d.VisitYear * 12 + d.VisitMonth
ureg = d.groupby("UserId").Destination.nunique()
multi = ureg[ureg >= 2].index
RES["multi"] = {"n_users": int(d.UserId.nunique()), "n_multi": int(len(multi)), "n_three": int((ureg == 3).sum()),
                "share": len(multi) / d.UserId.nunique() * 100}
dm_ = d[d.UserId.isin(multi)]
first = dm_.groupby(["UserId", "Destination"]).ym.min().reset_index()
pairs = []
for uid, g in first.groupby("UserId"):
    g = g.sort_values("ym")
    regs = list(g.Destination)
    combo = " + ".join(sorted(regs))
    order = "sama" if g.ym.nunique() < len(g) else " → ".join(regs)
    pairs.append({"UserId": uid, "combo": combo, "order": order, "first": regs[0] if order != "sama" else None,
                  "gap_bulan": int(g.ym.max() - g.ym.min())})
pairs = pd.DataFrame(pairs)
save("multi_pairs", pairs)
RES["multi_combo"] = pairs.combo.value_counts().to_dict()
RES["multi_order"] = pairs.order.value_counts().to_dict()
RES["multi_gap_median"] = float(pairs.gap_bulan.median())
RES["multi_same_month"] = float((pairs.gap_bulan == 0).mean() * 100)
# profil: asal & mode wisatawan lintas wilayah vs satu wilayah
up = d.drop_duplicates("UserId").set_index("UserId")
up["multi"] = up.index.isin(multi)
t_or = pd.crosstab(up.multi, up.Origin)
co, po, _, _ = stats.chi2_contingency(t_or)
RES["multi_origin"] = {"chi2": co, "p": po, "V": np.sqrt(co / t_or.values.sum()),
                       "dom_multi": (t_or.loc[True, "Domestik"] / t_or.loc[True].sum() * 100),
                       "dom_single": (t_or.loc[False, "Domestik"] / t_or.loc[False].sum() * 100)}
# rating wisatawan lintas wilayah vs satu wilayah
rm_, rs_ = d.loc[d.UserId.isin(multi), "Rating"], d.loc[~d.UserId.isin(multi), "Rating"]
U2, pu2 = stats.mannwhitneyu(rm_, rs_)
RES["multi_rating"] = {"mean_multi": rm_.mean(), "mean_single": rs_.mean(), "p": pu2, "r": 1 - 2 * U2 / (len(rm_) * len(rs_))}
# objek yang dipilih di wilayah kedua (setelah wilayah pertama)
nxt = []
for _, r in pairs[pairs.order != "sama"].iterrows():
    regs = r.order.split(" → ")
    for later in regs[1:]:
        g = dm_[(dm_.UserId == r.UserId) & (dm_.Destination == later)]
        for a, rt in zip(g.Attraction, g.Rating):
            nxt.append({"from": regs[0], "to": later, "Attraction": a, "Rating": rt, "UserId": r.UserId})
nxt = pd.DataFrame(nxt)
save("multi_next", nxt)
# objek pilihan wisatawan lintas wilayah di setiap wilayah (semua urutan)
pick = (dm_.groupby(["Destination", "Attraction"]).agg(n_user=("UserId", "nunique"), rating=("Rating", "mean")).reset_index())
pick["share"] = pick.n_user / pick.groupby("Destination").n_user.transform("sum")
save("multi_pick", pick)

# ---------------------------------------------------------------- 9. bahan rekomendasi wisatawan
reg_med = dest.groupby("Destination").rating_mean.median().to_dict()
RES["reg_med"] = reg_med
json.dump(RES, open(OUT / "extra.json", "w"), indent=1, default=float)
print(json.dumps({k: v for k, v in RES.items() if k in ("kw_dest_user", "kw_dest_review", "mw_origin", "chi_month_dest", "kw_month_rating",
                                                         "or_model", "multi", "multi_combo", "multi_order", "multi_gap_median",
                                                         "multi_same_month", "multi_origin", "multi_rating", "high_by_dest")},
                 indent=1, default=lambda x: round(float(x), 4)))
