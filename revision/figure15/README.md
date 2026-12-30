# Figure 15: visualization of example tissue growth from uniform seeding

Figure 15 of the article shows replicate 0 (y1 = 123) of the leaping configuration with P = 16 emulated
processors, a 128 × 128 × 128 array, and 2,097 uniformly seeded cells (0.1% seeding density): the initial
seeding and the array at the first time step at which the volume coverage reaches 30%, 60%, and 90%.

The snapshots come from a run of the serial CA (`../../ca/serial`) with a visualization hook that writes the
occupancy of the array at these four moments. The hook does not change the simulation: the run summary
(`run/run_summary.dat`) is identical, field for field, to the line of leaping replicate 0 in
`../../stats/results/emul2097/summary_all.dat`, except for the wall-clock time.

| Path | Contents |
|---|---|
| `ca_hook/` | `snapocc.f` (writes `snap_<n>.raw`, one byte per site, 1 = cell, x fastest, and a line in `snaps.txt`), and `main3d.f.diff` and `Makefile.diff` against `../../ca/serial` (three calls to `snapocc` and its object file). The other sources are those of `../../ca/serial`. |
| `run/` | inputs (`cell3d.data`, `rng.data`), outputs (`run_summary.dat`, `growth.dat`), the four snapshots `snap_0.raw` to `snap_3.raw` (128³ bytes each), and `snaps.txt` (snapshot, iteration, time in days, volume coverage). |
| `vox.c` | orthographic voxel ray caster used for the panels. Build: `gcc -O2 -o vox vox.c -lm`. |
| `make_fig15.py` | composes the figure. `python3 make_fig15.py` writes `Figure15.png` (300 dpi), byte-identical to the image in the article. `python3 make_fig15.py --600dpi` renders the panels at twice the resolution and writes `Figure15_600dpi.png`. Needs numpy, matplotlib, and the TeX Gyre Pagella font. |
| `check_snapshots.py` | checks the snapshots against the caption (time, occupancy, boundary and interior occupancy). Output in `check_snapshots_output.txt`. |

To regenerate the snapshots: copy `../../ca/serial`, add `ca_hook/snapocc.f`, apply the two diffs, build with
the Makefile, and run in a folder containing `run/cell3d.data` and `run/rng.data`.
