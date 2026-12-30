"""Supplementary Table S2: all specified Welch and paired equivalence contrasts of the four growth studies
(78 principal and 12 exploratory Welch contrasts, 54 of the 90 rows also carry a paired MLCG result).
Differences are A minus B, with 90% confidence intervals in % of the study reference mean (balanced single stream
for the emulated studies, single process for MPI). Equivalence margin: +-1% of that mean.
Principal: contrasts among the balanced-seeding configurations, each versus the reference, and serial vs serialb.
Exploratory: global-seeding single stream (serial) vs the parallel MLCG arms (emulated studies only).
Paired sensitivity analysis: contrasts between two MLCG arms (shared replicate segments).
usage: python3 make_table_S2.py <repo>/stats/results <p54_per_run.csv>"""
import sys, math
import numpy as np, pandas as pd
from scipy import stats
R, P54 = sys.argv[1], sys.argv[2]
STUDIES = [("Emulated P16 210 cells", f"{R}/emul210/per_run.csv", "serialb"),
           ("Emulated P16 2097 cells", f"{R}/emul2097/per_run.csv", "serialb"),
           ("MPI P16 210 cells", f"{R}/mpi210/per_run.csv", "serial"),
           ("Emulated P54 177 cells", P54, "serialb")]
MLCG = {"leap", "block", "serial", "serialb"}
rows = []
for name, f, ref in STUDIES:
    d = pd.read_csv(f)
    if ref == "serialb":
        prin = [("leap", "serialb"), ("block", "serialb"), ("mrg", "serialb"), ("leap", "block"), ("leap", "mrg"), ("block", "mrg")]
        if "serial" in set(d.arm): prin = [("serial", "serialb")] + prin
        expl = [("serial", "leap"), ("serial", "block")] if "serial" in set(d.arm) else []
    else:
        prin = [("leap", "serial"), ("block", "serial"), ("mrg", "serial"), ("leap", "block"), ("leap", "mrg"), ("block", "mrg")]
        expl = []
    for role, pairs in [("principal", prin), ("exploratory", expl)]:
        for a, b in pairs:
            for m in ["T_conf_days", "t50_days", "t90_days"]:
                x = d[d.arm == a].sort_values("rep")[m].values; y = d[d.arm == b].sort_values("rep")[m].values
                r = d[d.arm == ref][m].mean(); delta = 0.01 * r
                va, vb = x.var(ddof=1) / len(x), y.var(ddof=1) / len(y); se = math.sqrt(va + vb)
                df = (va + vb) ** 2 / (va ** 2 / (len(x) - 1) + vb ** 2 / (len(y) - 1)); dm = x.mean() - y.mean()
                t = stats.t.ppf(0.95, df)
                row = dict(study=name, role=role, A=a, B=b, metric=m, reference_mean=r, diff_pct=100 * dm / r,
                           welch_ci90_lo=100 * (dm - t * se) / r, welch_ci90_hi=100 * (dm + t * se) / r,
                           welch_tost_p=max(1 - stats.t.cdf((dm + delta) / se, df), stats.t.cdf((dm - delta) / se, df)),
                           paired_ci90_lo=np.nan, paired_ci90_hi=np.nan, paired_tost_p=np.nan)
                if a in MLCG and b in MLCG:
                    dd = x - y; n = len(dd); s = dd.std(ddof=1) / math.sqrt(n); tp = stats.t.ppf(0.95, n - 1)
                    row.update(paired_ci90_lo=100 * (dd.mean() - tp * s) / r, paired_ci90_hi=100 * (dd.mean() + tp * s) / r,
                               paired_tost_p=max(1 - stats.t.cdf((dd.mean() + delta) / s, n - 1), stats.t.cdf((dd.mean() - delta) / s, n - 1)))
                rows.append(row)
w = pd.DataFrame(rows); w.to_csv("Table_S2_equivalence_contrasts.csv", index=False)
p = w[w.role == "principal"]
print(f"Welch principal {len(p)}, exploratory {(w.role == 'exploratory').sum()}, total {len(w)}, paired {w.paired_tost_p.notna().sum()}")
print("principal Welch CI %.3f to %.3f, all Welch %.3f to %.3f, max Welch TOST p %.3g" % (p.welch_ci90_lo.min(), p.welch_ci90_hi.max(), w.welch_ci90_lo.min(), w.welch_ci90_hi.max(), w.welch_tost_p.max()))
print("paired CI %.3f to %.3f, max paired TOST p %.3g" % (w.paired_ci90_lo.min(), w.paired_ci90_hi.max(), w.paired_tost_p.max()))
for s, g in w.groupby("study", sort=False):
    gp = g[g.role == "principal"]; gr = gp[gp.B.isin(["serialb", "serial"]) & (gp.A != "serial")]
    print(f"  {s}: reference-only {gr.welch_ci90_lo.min():.3f} to {gr.welch_ci90_hi.max():.3f} | principal {gp.welch_ci90_lo.min():.3f} to {gp.welch_ci90_hi.max():.3f} | paired {g.paired_ci90_lo.min():.3f} to {g.paired_ci90_hi.max():.3f} | max TOST p {g.welch_tost_p.max():.3g}")
