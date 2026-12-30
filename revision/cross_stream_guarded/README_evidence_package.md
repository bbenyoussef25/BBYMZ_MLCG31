# Bioengineering 4814201 — reviewer-response evidence, 27 December 2026

Reviewer-response evidence. No production code has been changed. The package supplements the manuscript revision. Source and recorded run data are copied from AppliedSciences_code_and_results.zip, nested within MLCG61_Task_1_10_Evidence_Package_r2.zip at T110_evidence_r2/inputs. SHA-256 of nested archive: de4fa1bbb15d2f50bf1790767584484af57fd4b76e0c7e422674a812b394479f. The submitted manuscript SHA-256 is 03b46cc765897f43ab486962d5797275dd42143b2bbd0b87cac1cf3bd99cddae. No other runs or manuscripts are cited as publication evidence.

## Contents and reproduction

- leap_periods.csv: exact periods and multipliers for P=1..256; cumulative cycle-count columns approximate Crush and BigCrush as 2^35 and 2^38 draws, not measured counts. period_sweep.py regenerates it.
- equivalence.csv: 60 principal Welch TOST contrasts and 45 paired MLCG sensitivity contrasts; 90% CI scaled by each study's observed reference mean, not a formal population ratio. The CSV reproduces from the archived four-decimal run records using equivalence.py (Python, pandas, numpy, scipy). Paired comparisons include exploratory cross-seeding MLCG comparisons; the primary flag identifies the principal design. No new growth simulations.
- pair_diagnostics.csv: 4,320 rows, all pairs at lags -1,0,+1, k=0,1,9,19 per construction. Nominal Pearson t-tests and 16x16 contingency chi-square tests. Correction uses Bonferroni over all rows for each diagnostic. These are descriptive iid-reference diagnostics, not evidence of independence. In MLCG rows exact_matches verifies the modular relation at every aligned pair; in MRG rows the fields are blank (not applicable).
- selected_smallcrush.csv and selected_runs/: 60 guarded separate component tests (3 schemes * 2 replicate indices * 10 component tests). Codes: scheme 0=leap, 1=block, 2=MRG. Counts reflect all calls from individual test reset. All 90 statistics are included. TestU01 p=0/1 is a numeric returned value, not assertion of mathematical zero/one. Logs retain descriptive output. Counts max=3,217,229. No uninterrupted SmallCrush result is claimed for the CA finite block allocations.
- smallcrush_runs/: six intentionally aborted full round-robin tests (exit 3, ALLOCATION EXCEEDED). The full battery exceeds the allocation; these are negative controls, not completed results. sc_uninterrupted_leap.txt: separate unguarded leap-only exploratory contiguous-sequence test; not a bounded run. sc_serial_count.txt: instrumented full serial SmallCrush exact 226,633,943 draws, seed 123.
- The archive includes copies of the two movement sources and wrappers for static inspection, plus the three original per_run.csv records. The local system had no Fortran compiler, so no new compiled Fortran regression was performed. Author should compare copies to the frozen submitted source before confirming no simulation impact.

On Linux/WSL with gcc, Python numpy/scipy/pandas, and TestU01 1.2.3:
    gcc -O3 streams.c -o streams
    gcc -O3 mrg_streams.c -o mrg_streams
    python verify_mrg.py
    OPENBLAS_NUM_THREADS=1 python diagnostic_all.py
    python equivalence.py
    python period_sweep.py
    T=/path/to/testu01
    export LD_LIBRARY_PATH="$T/lib"
    gcc -O2 interleaved_selected.c -I"$T/include" -L"$T/lib" -ltestu01 -lprobdist -lmylib -lm -o interleaved_selected
    mkdir -p selected_runs
    for s in 0 1 2; do for k in 0 19; do for t in $(seq 1 10); do ./interleaved_selected "$s" "$k" "$t" > "selected_runs/sc_${s}_${k}_${t}.txt" 2>&1 || exit 1; done; done; done
    python collect_selected.py
    gcc -O2 count_smallcrush.c -I"$T/include" -L"$T/lib" -ltestu01 -lprobdist -lmylib -lm -o count_smallcrush
    ./count_smallcrush 123 1 1 > sc_serial_count.txt

Negative-control/diagnostic reproduction only:
    gcc -O2 interleaved.c -I"$T/include" -L"$T/lib" -ltestu01 -lprobdist -lmylib -lm -o interleaved
    ./interleaved 0 0   # expected exit 3 due to guard
    gcc -O2 uninterrupted_leap.c -I"$T/include" -L"$T/lib" -ltestu01 -lprobdist -lmylib -lm -o uninterrupted_leap
    ./uninterrupted_leap 0 0 # only use this unguarded driver for leaping contiguous-stream exploration, never as finite block evidence

The original TestU01 1.2.3 source was taken from the earlier TestU01 build kit (Task 1.8) and built statically for the new tests. The exact archived library source commit is recorded in environment.txt. Reported times and last-bit numeric values can vary across environments. SHA256SUMS authenticates the delivered files, not a claim of environment-independent byte-identical reruns.
