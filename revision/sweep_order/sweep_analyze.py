"""Sweep-order experiment: share of new motion (and division) directions per axis, and time to confluence,
for the original loop nesting (archived runs, stats/results/emul210) and the variants with y or z innermost.
usage: python3 sweep_analyze.py <runs_dir> <repo>/stats/results/emul210/per_run.csv"""
import sys, glob, os
import numpy as np, pandas as pd
from scipy import stats
RUNS, ARCH = sys.argv[1], sys.argv[2]
rows = []
for v, lab in [("y", "z-x-y (y innermost)"), ("z", "y-x-z (z innermost)")]:
    for arm in ["serialb", "mrg"]:
        for k in range(10):                       # replicates 0-9 (design of the variants)
            f = open(os.path.join(RUNS, v, arm, f"rep{k}", "run_summary.dat")).read().split()
            rows.append(dict(order=lab, arm=arm, rep=k, Tc=float(f[7]),
                             **{f"d{c}": int(x) for c, x in zip("ENWSUD", f[15:21])},
                             **{f"m{c}": int(x) for c, x in zip("ENWSUD", f[21:27])}))
a = pd.read_csv(ARCH)
for _, r in a[a.arm.isin(["serialb", "mrg"]) & (a.rep < 10)].iterrows():   # matched replicates 0-9
    rows.append(dict(order="z-y-x (original)", arm=r.arm, rep=int(r.rep), Tc=r.T_conf_days,
                     **{f"d{c}": int(r[f"div_{c}"]) for c in "ENWSUD"}, **{f"m{c}": int(r[f"mig_{c}"]) for c in "ENWSUD"}))
d = pd.DataFrame(rows)
for p in "dm":
    tot = d[[f"{p}{c}" for c in "ENWSUD"]].sum(axis=1)
    for ax, cs in [("x", "EW"), ("y", "NS"), ("z", "UD")]:
        d[f"{p}_{ax}"] = (d[[f"{p}{c}" for c in cs]].sum(axis=1) / tot * 3 - 1) * 100
d.to_csv("sweep_per_run.csv", index=False)
print("Motion-direction share per axis, % excess over 1/3 (mean +- SD):")
print(d.groupby(["order", "arm"])[["m_x", "m_y", "m_z"]].agg(["mean", "std"]).round(3).to_string())
print("\nDivision-direction share per axis, % excess over 1/3 (mean):")
print(d.groupby(["order"])[["d_x", "d_y", "d_z"]].mean().round(3).to_string())
print("\nTime to confluence vs original order, same seeds (replicates 0-9):")
for o in ["z-x-y (y innermost)", "y-x-z (z innermost)"]:
    for arm in ["serialb", "mrg"]:
        x = d[(d.order == o) & (d.arm == arm)].sort_values("rep").Tc.values
        y = d[(d.order == "z-y-x (original)") & (d.arm == arm) & (d.rep < 10)].sort_values("rep").Tc.values
        print(f"  {o:22s} {arm:8s} diff {100*(x.mean()/y.mean()-1):+.3f}%  Welch p = {stats.ttest_ind(x, y, equal_var=False).pvalue:.3f}"
              f"  paired p = {stats.ttest_rel(x, y).pvalue:.3f}")
