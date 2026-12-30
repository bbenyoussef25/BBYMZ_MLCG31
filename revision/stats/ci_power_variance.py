"""Revision analyses from the archived per-run records (stats/results/*/per_run.csv):
90% Welch confidence intervals (configuration minus reference, % of the reference mean),
minimum detectable difference at 80% power, TOST power, and the Brown-Forsythe variance test.
usage: python3 ci_power_variance.py <repo>/stats/results  > ci_power_variance.txt"""
import sys, math, csv
import numpy as np, pandas as pd
from scipy import stats
R = sys.argv[1]
STUD = [("Emulation 210", "emul210", "serialb"), ("Emulation 2097", "emul2097", "serialb"), ("MPI 210", "mpi210", "serial")]
MET = ["T_conf_days", "t50_days", "t90_days"]
def welch(x, y):
    va, vb = x.var(ddof=1)/len(x), y.var(ddof=1)/len(y); se = math.sqrt(va+vb)
    df = (va+vb)**2/(va**2/(len(x)-1)+vb**2/(len(y)-1)); return x.mean()-y.mean(), se, df
def tost_power(se, df, delta, true):
    t = stats.t.ppf(0.95, df)   # equivalence shown if (d - t se, d + t se) inside (-delta, delta)
    lo, hi = -delta + t*se, delta - t*se
    return max(0.0, stats.norm.cdf((hi-true)/se) - stats.norm.cdf((lo-true)/se)) if hi > lo else 0.0
rows = []
for lab, d, ref in STUD:
    df_ = pd.read_csv(f"{R}/{d}/per_run.csv")
    for cfg in ["leap", "block", "mrg"]:
        for m in MET:
            x, y = df_[df_.arm == cfg][m].values, df_[df_.arm == ref][m].values
            dd, se, dof = welch(x, y); t = stats.t.ppf(0.95, dof); rm = y.mean()
            delta = 0.01*rm
            p = max(1-stats.t.cdf((dd+delta)/se, dof), stats.t.cdf((dd-delta)/se, dof))
            rows.append([lab, cfg, m, 100*dd/rm, 100*(dd-t*se)/rm, 100*(dd+t*se)/rm, p])
    print(f"== {lab}")
    for m in MET:
        sds = {a: df_[df_.arm == a][m].std(ddof=1) for a in df_.arm.unique()}
        rm = df_[df_.arm == ref][m].mean(); n = 20
        s = math.sqrt(np.mean([v**2 for v in sds.values()]))
        se = s*math.sqrt(2/n); dof = 2*n-2
        mdd = (stats.t.ppf(0.975, dof)+stats.t.ppf(0.80, dof))*se
        print(f"  {m}: pooled SD {s:.4f} d, MDD(80%, two-sided 5%) = {100*mdd/rm:.3f}% ; "
              f"TOST power at true 0: {tost_power(se, dof, 0.01*rm, 0):.3f}, at 0.5%: {tost_power(se, dof, 0.01*rm, 0.005*rm):.3f}")
    arms = sorted(df_.arm.unique())
    print("  Brown-Forsythe T_conf across", arms, "p = %.3f" % stats.levene(*[df_[df_.arm == a].T_conf_days for a in arms], center="median").pvalue)
w = csv.writer(open("ci_table.csv", "w", newline=""))
w.writerow(["study", "cfg", "metric", "diff", "lo", "hi", "tost_p"]); w.writerows(rows)
print("wrote ci_table.csv")
