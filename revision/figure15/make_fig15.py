"""Figure 15: visualization of example tissue growth from uniform seeding (128^3 array, leaping with
P = 16, 2,097 seed cells, replicate 0, y1 = 123). Renders the four lattice snapshots in run/ with the
voxel ray caster vox.c (build: gcc -O2 -o vox vox.c -lm).
usage: python3 make_fig15.py            -> Figure15.png (300 dpi), byte-identical to the article's figure
       python3 make_fig15.py --600dpi   -> Figure15_600dpi.png (panels rendered at 2000 px, saved at 600 dpi)"""
import sys
import subprocess, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib import font_manager as fm
import glob as _g
for f in _g.glob("/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyrepagella-*.otf"): fm.fontManager.addfont(f)
plt.rcParams.update({"font.family": "TeX Gyre Pagella", "mathtext.fontset": "custom", "mathtext.rm": "TeX Gyre Pagella",
                     "mathtext.it": "TeX Gyre Pagella:italic", "mathtext.bf": "TeX Gyre Pagella:bold", "font.size": 10.1})

HI = "--600dpi" in sys.argv
N, W = 128, (2000 if HI else 1000)
SC = W / 1000.0          # pixel-unit constants below scale with the render size
DPI = 600 if HI else 300
OUT = "Figure15_600dpi" if HI else "Figure15"
CAM = (1.0, -0.8, 0.75)
RUN = "run"
snaps = [l.split() for l in open(f"{RUN}/snaps.txt")]
BASE = np.array([196, 78, 62]) / 255.0          # tissue colour (single hue)
LIGHT = {2: 0.80, 3: 0.62, 6: 1.00, 1: 0.5, 4: 0.5, 5: 0.5}   # +x, -y, +z faces visible

EMPTY = np.array([236, 233, 228]) / 255.0

def render(i, mode):
    out = subprocess.run(["./vox", f"{RUN}/snap_{i}.raw", str(N), str(W), str(W), *map(str, CAM), f"r{i}.bin", str(mode), "0.97"],
                         capture_output=True, text=True, check=True).stdout.split()
    r, u, d, S = np.array(out[0:3], float), np.array(out[3:6], float), np.array(out[6:9], float), float(out[9])
    b = open(f"r{i}.bin", "rb").read()
    face = np.frombuffer(b[:W * W], np.uint8).reshape(W, W)
    ao = np.frombuffer(b[W * W:2 * W * W], np.uint8).reshape(W, W).astype(float)
    dep = np.frombuffer(b[2 * W * W:], np.float32).reshape(W, W)
    hit = face > 0
    lit = np.vectorize(lambda f: LIGHT.get(int(f), 1.0))(face) if False else np.choose(face, [1, .5, .80, .62, .5, .5, 1.0])
    shade = lit * (1 - 0.05 * ao)
    dn = np.zeros_like(dep);
    if hit.any():
        lo, hi = dep[hit].min(), dep[hit].max(); dn[hit] = (dep[hit] - lo) / max(hi - lo, 1e-6)
    img = np.ones((W, W, 3))
    if mode == 0:
        col = BASE[None, None, :] * shade[..., None]
        fog = 0.30 * dn[..., None]
    else:   # cutaway: ao holds occupancy of the surface site
        lit2 = np.choose(face, [1, .5, .86, .72, .5, .5, 1.0])
        base = np.where((ao > 0)[..., None], BASE[None, None, :], EMPTY[None, None, :])
        col = base * lit2[..., None]
        fog = 0.0 * dn[..., None]
    col = col * (1 - fog) + fog * 1.0
    img[hit] = col[hit]
    return img, hit, (r, u, d, S)

def proj(P, basis):
    r, u, d, S = basis
    q = np.array(P, float) - N / 2.0
    return W / 2.0 + q @ r / S, W / 2.0 - q @ u / S

def box(ax, basis, hit, cut=False):
    r, u, d, S = basis
    C = lambda x, y, z: (x * N, y * N, z * N)
    edges = []
    for a in (0, 1):
        for b in (0, 1):
            edges += [(C(0, a, b), C(1, a, b), ("x", a, b)), (C(a, 0, b), C(a, 1, b), ("y", a, b)), (C(a, b, 0), C(a, b, 1), ("z", a, b))]
    cam = -d
    for P0, P1, _ in edges:
        mid = (np.array(P0) + np.array(P1)) / 2 / N   # in [0,1]^3
        # the two faces containing this edge: coordinates fixed at 0 or 1
        normals = []
        for k in range(3):
            if mid[k] in (0.0, 1.0):
                nrm = np.zeros(3); nrm[k] = 1 if mid[k] == 1.0 else -1; normals.append(nrm)
        back = all(nrm @ cam < 0 for nrm in normals)
        if cut:   # outer edges touching the removed corner (N,0,N) end at the cut
            corner = np.array([N, 0, N], float); A, B = np.array(P0, float), np.array(P1, float)
            if np.allclose(A, corner) or np.allclose(B, corner):
                far = B if np.allclose(A, corner) else A
                P0, P1 = far, (far + corner) / 2
        x0, y0 = proj(P0, basis); x1, y1 = proj(P1, basis)
        if back:
            ax.plot([x0, x1], [y0, y1], color="0.55", lw=0.7, ls=(0, (3, 3)), zorder=1)
        else:
            ax.plot([x0, x1], [y0, y1], color="0.25", lw=0.8, zorder=3)

def cut_edges(ax, basis):
    h = N / 2
    lo, hi = np.array([h, 0, h]), np.array([N, h, N])      # removed octant [h,N] x [0,h] x [h,N]
    for k in range(3):
        for a in (0, 1):
            for b in (0, 1):
                P0 = np.where(np.arange(3) == k, lo, 0.0); P1 = np.where(np.arange(3) == k, hi, 0.0)
                o = [j for j in range(3) if j != k]
                for j, sel in zip(o, (a, b)):
                    P0[j] = P1[j] = (lo[j], hi[j])[sel]
                ends = [tuple(P0), tuple(P1)]
                if any(np.allclose(e, [N, 0, N]) for e in ends):   # edges of the removed corner itself
                    continue
                x0, y0 = proj(P0, basis); x1, y1 = proj(P1, basis)
                ax.plot([x0, x1], [y0, y1], color="0.25", lw=0.8, zorder=3)

def edge_labels(ax, basis):
    """Label the edges parallel to x, y and z with the array size (128 sites)."""
    cx, cy = proj((N / 2, N / 2, N / 2), basis)
    for (P0, P1), lab in zip([((0, 0, 0), (N, 0, 0)), ((N, 0, 0), (N, N, 0)), ((0, 0, 0), (0, 0, N))], "xyz"):
        x0, y0 = proj(P0, basis); x1, y1 = proj(P1, basis)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        v = np.array([mx - cx, my - cy]); v /= np.hypot(*v)
        ha = "right" if v[0] < -0.6 else ("left" if v[0] > 0.6 else "center")
        va = "top" if v[1] > 0.6 else ("bottom" if v[1] < -0.6 else "center")
        if lab == "x": ha, va = "right", "top"
        if lab == "y": ha, va = "left", "top"
        ax.text(mx + 14 * SC * v[0], my + 14 * SC * v[1], f"$N_{lab}$ = {N}", fontsize=9.5, ha=ha, va=va, color="0.15", zorder=5)

labels = ["(a) Initial seeding", "(b) 30% volume coverage", "(c) 60% volume coverage", "(d) 90% volume coverage"]
fig, axs = plt.subplots(2, 2, figsize=(6.6, 7.3), dpi=DPI)
axs = axs.ravel()
plt.subplots_adjust(left=0.005, right=0.995, top=0.995, bottom=0.125, wspace=0.03, hspace=0.17)
for i, ax in enumerate(axs):
    img, hit, basis = render(i, 0 if i == 0 else 1)
    rgba = np.dstack([img, hit.astype(float)])        # transparent background so back edges show
    box(ax, basis, hit, cut=(i > 0))
    if i > 0: cut_edges(ax, basis)
    edge_labels(ax, basis)
    ax.imshow(rgba, zorder=2, interpolation="lanczos")
    n_, it, day, cov = snaps[i]
    sub = f"$t$ = {float(day):.3f} days, {100 * float(cov):.2f}% of sites occupied" if i else f"$t$ = 0, 2,097 cells ({100 * float(cov):.2f}% of sites)"
    ax.text(0.5, 0.0, labels[i] + "\n" + sub, transform=ax.transAxes, ha="center", va="top", fontsize=10.1, linespacing=1.25)
    ax.set_xlim(-70 * SC, W - 30 * SC); ax.set_ylim(W - 20 * SC, 30 * SC); ax.axis("off")
from matplotlib.patches import Patch
fig.legend(handles=[Patch(facecolor=BASE * 0.93, edgecolor="0.4", lw=0.4, label="Site occupied by a cell"),
                    Patch(facecolor=EMPTY * 0.93, edgecolor="0.4", lw=0.4, label="Empty site")],
           loc="lower center", ncol=2, frameon=False, fontsize=9.5, handlelength=1.2, handleheight=1.0,
           columnspacing=2.0, bbox_to_anchor=(0.5, 0.0))
fig.savefig(OUT + ".png", dpi=DPI, facecolor="white")
print("saved", OUT + ".png")
