### mlcg31: parallel random number streams for 3D tissue growth

Companion repository for "Assessing Random Number Streams for Parallel 3D Tissue-Growth Simulation: Statistical Testing, Lattice Quality and Period Sufficiency" by Belgacem Ben Youssef and Mansour Zuair. Updated for the first revision of the article (December 2026); not yet a published release. The analyses added in the revision are in `revision/` (see `revision/README.md`).

Generator: prime-modulus multiplicative linear congruential generator (MLCG), m = 2^31 - 1 = 2147483647,
a = 62089911, base seed 123, with parallel streams by leaping and by block splitting; MRG32k3a for comparison.

##### Contents

|Folder|Contents|Article|
|-|-|-|
|`ca/serial/`|serial cellular automaton (CA) with emulated processor streams (`rng\\\_emul.f90`): configurations serial, serialb, leap, block, mrg|Sections 3.8, 4.5|
|`ca/mpi/`|MPI slab CA with the stream configurations (`rng\\\_arms.f90`, `power\\\_mod.f`, `xchg.f`); `rngcheck/` checks the seed initialization and leaped generation without MPI|Sections 3.8, 4.5–4.6, Appendix|
|`spectral/`|exact spectral test (`spec.py`), scan of all leap multipliers P = 1–256 (`scan.py`), results `spec.json`, `scan.json`|Tables 3, 5; Figure 12|
|`testu01/`|SmallCrush, Crush and BigCrush drivers with their complete reports; Crush on MRG32k3a (`mrgcrush/`)|Tables 4, 6, 7; Sections 3.6, 4.2–4.3|
|`period/`|random draws per site R for lattices 100^3–415^3 at four seeding densities (32 runs): scripts, `rscan.json`, `rscan\\\_table.txt`, Figure 13 script, two exploratory runs|Section 4.4; Tables 10–11; Figure 13|
|`stats/`|analysis scripts (Welch, Kolmogorov–Smirnov, TOST, chi-square isotropy, Kruskal–Wallis, Mann–Whitney) and their outputs for the four studies (`results/emul210`, `emul2097`, `mpi210`, `mpival64`), including the per-run tables|Sections 4.5–4.6; Tables 12, 16; Figures 14, A3|
|`data/`|run records of the replicate studies: for the 180 runs of the 210-cell studies the growth curve (`growth.dat`), `run\\\_summary.dat` and `rng.data` (`data/emul210/runs/`, `data/mpi210/runs/`); per-run tables of the random numbers drawn per processor for all 280 runs, and a summary|Sections 4.4–4.6|
|`figures/`|scripts for Figures 1–12, A1 and A2 (`make\\\_all.sh`), replacement captions for Figures 6–7, and all outputs in `out/`|all figures|
|`verify/`|`verify.py`: independent checks of the reference states, the draw records and the equivalence results; `tost.csv`: Welch and paired TOST results|—|
|`revision/`|records, code and outputs of the analyses added in the first revision: direction-change evidence, TestU01 control runs, cross-stream diagnostics, the sweep-order and P = 54 studies, Supplementary Tables S1 and S2, the revised Figure 4, 600-dpi Figures 4 and 12, and Figure 15 with its sources and a 600-dpi version; own README and `SHA256SUMS`|Sections 3.2.2–3.2.3, 3.4.1, 3.6, 3.9, 4.3, 4.5; Tables 8, 9, 13–15; Figures 4, 12, 15; Tables S1, S2|

Each folder has its own README with build and run instructions.

##### Quick verification

From the repository root: `python -m pip install -r requirements.txt`, then `python verify/verify.py`. It checks the
recorded results (20 reference states, 280 per-run records, 180 raw draw summaries, 280 `summary\\\_all.dat` lines,
72 Welch and 45 paired TOST results) and does not rerun a simulation. For the spectral, CA, TestU01, period and directional analyses follow
the READMEs of the folders; run expensive experiments in a separate working copy.

Requirements: Python 3 with numpy, pandas, scipy and matplotlib (figures also need the TeX Gyre Pagella font);
gfortran and an MPI implementation with `mpif90` for the CA codes; TestU01 1.2.3 (`testu01/bigcrush/setup\\\_testu01.sh`
installs it).

##### Stream convention

Rank r of P starts at a^r times the replicate seed modulo m, and draw j (j = 1, 2, ...) returns the state with
exponent jP + r relative to that seed; a seed is never returned. Interleaving the rank outputs reconstructs the
serial sequence from its P-th returned output on. With block splitting, rank r starts at a^(rL) times the
replicate seed and returns the next L states. Replicate k uses the seed a^(kPL) y1. For the studied P = 16,
L = 6500000 and K = 20 replicates, the 2080000000 allocated states fit within the period 2147483646. Leaping
stays within the intended replicate segment when each rank draws at most L - 1 numbers; block splitting allows
L. Nonoverlap holds within a configuration and does not by itself establish statistical independence.

##### Records and caveats

* MPI single-process reference, replicate 0: the original run had L = 6500000 in `rng.data` instead of the
intended 104000000. It was rerun separately with L = 104000000; the growth curve is byte-identical and every
field of `run\\\_summary.dat` agrees except the wall-clock time, so no result of the article changes (for k = 0
and P = 1 the seed and the multiplier do not depend on L). `data/mpi210/runs/serial/rep0/` holds the rerun's
files; the original and rerun files are compared in `data/mpi210/rerun\\\_rep0/`.
* The overrun flag is a check for block splitting, not a general check for leaping. MRG32k3a streams are 2^127
draws apart, far beyond the observed consumption.
* The 2097-cell study has no individual run folders, but the `run\\\_summary.dat` line of each of its 100 runs is
in `stats/results/emul2097/summary\\\_all.dat` (as for the other studies), and `data/emul2097/max\\\_draws.csv` is
built from it.
* Growth curves are included for the two 210-cell studies (180 runs): `python stats/analyze\\\_growth.py data/emul210`
and `python stats/analyze\\\_growth\\\_mpi.py data/mpi210` regenerate `per\\\_run.csv`, `tests.txt`, `arm\\\_summary.csv`,
`table\\\_growth.tex`, Figure 14 (210 cells) and Figure A3 into `data/<study>/results/`, identical to
`stats/results/` (the PDF figures differ only in their embedded creation date). The 2097-cell study's growth curves were not kept; its results are given as computed.

##### Statistical analysis in verify/

`verify.py` uses the balanced single-stream reference (serialb) for the emulation and serial for MPI, a margin of
±1 % of the reference mean (treated as fixed), and Welch and paired 90 % t confidence intervals with TOST
p-values. Pairing is by replicate index, for MLCG configurations only; it is a sensitivity analysis, not a proof
of independence between replicate differences. The rounded per-run values are used. Directional statistics and
KS tests are computed by the scripts in `stats/`.

##### Citation and license

Repository: https://github.com/bbenyoussef25/BBYMZ\_MLCG31

Cite the companion article; the final bibliographic record, release tag and DOI will be added on publication. The code and data are released under the MIT License (see `LICENSE`).

