"""Check the Figure 15 snapshots against the caption: occupancy, time, and boundary versus interior occupancy.
usage: python3 check_snapshots.py   (run from revision/figure15/)"""
import numpy as np
N = 128
for i, line in enumerate(open('run/snaps.txt')):
    n, it, day, cov = line.split()
    a = np.fromfile(f'run/snap_{i}.raw', np.uint8).reshape(N, N, N)   # x fastest
    b = np.ones_like(a, bool); b[1:-1, 1:-1, 1:-1] = False
    print(f'snapshot {n}: iteration {it}, t = {float(day):.3f} days, {a.sum():,} cells = {100 * a.mean():.2f}% of sites '
          f'(snaps.txt {100 * float(cov):.2f}%), boundary {100 * a[b].mean():.0f}%, interior {100 * a[~b].mean():.0f}%')
