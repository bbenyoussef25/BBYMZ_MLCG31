# Integration note for cross_stream_guarded/

`README_evidence_package.md` is the original README of the evidence package prepared for the revision. It is kept as the historical provenance record, with internal working notes removed for public release. Some of its statements refer to the original working copy and need the following translation in this repository.

- **Source and record copies.** The original package contained copies of the movement sources (`AppliedSciences_code_and_results/1_cellular_automaton/...`) and of the three `per_run.csv` files. They are omitted here because they are byte-identical to the repository files `ca/serial/{moveft3d.f, movdir3d.f, rng_emul.f90}`, `ca/mpi/{moveft3d.f, movdir3d.f, rng_arms.f90}`, and `stats/results/{emul210, emul2097, mpi210}/per_run.csv`. The two `prng_streams.f90` copies differ from the repository files only by a comment block that cites the sources of the MRG32k3a constants.
- **`equivalence.csv` (105 contrasts) is historical.** It is superseded for publication by `revision/stats/Table_S2_equivalence_contrasts.csv` (90 Welch rows, 54 of which carry a paired result), which adds the 12 exploratory Welch contrasts and the P = 54 study. The two files agree where they overlap.
- **`smallcrush_runs/`** holds six deliberately guard-aborted full-battery runs (exit 3, allocation exceeded), retained as negative controls. They are not completed results.
- **`sc_uninterrupted_leap.txt`** is an unguarded exploratory test of a contiguous leaped sequence, not a bounded test.

Reproduction in this repository (Linux, gcc, Python with numpy, scipy, pandas, TestU01 1.2.3 in `$T`):

    cd revision/cross_stream_guarded
    gcc -O3 streams.c -o streams && gcc -O3 mrg_streams.c -o mrg_streams
    python3 verify_mrg.py
    OPENBLAS_NUM_THREADS=1 python3 diagnostic_all.py        # pair_diagnostics.csv, cross_summary.txt
    python3 period_sweep.py                                 # leap_periods.csv (Supplementary Table S1)
    export LD_LIBRARY_PATH="$T/lib"
    gcc -O2 interleaved_selected.c -I"$T/include" -L"$T/lib" -ltestu01 -lprobdist -lmylib -lm -o interleaved_selected
    for s in 0 1 2; do for k in 0 19; do for t in $(seq 1 10); do ./interleaved_selected "$s" "$k" "$t" > "selected_runs/sc_${s}_${k}_${t}.txt" 2>&1; done; done; done
    python3 collect_selected.py                             # selected_smallcrush.csv
    gcc -O2 count_smallcrush.c -I"$T/include" -L"$T/lib" -ltestu01 -lprobdist -lmylib -lm -o count_smallcrush
    ./count_smallcrush 123 1 1 > sc_serial_count.txt        # 226,633,943 draws

    # historical 105-contrast analysis (reproduces equivalence.csv byte for byte):
    X=AppliedSciences_code_and_results/5_directional_statistics_KS/results; mkdir -p $X
    ln -s ../../../../../stats/results/emul210  $X/results_0.01pct_210cells
    ln -s ../../../../../stats/results/emul2097 $X/results_0.1pct_2097cells
    ln -s ../../../../../stats/results/mpi210   $X/results_mpi_0.01pct_210cells
    python3 equivalence.py

    # authoritative Supplementary Table S2
    cd ../stats && python3 make_table_S2.py ../../stats/results ../p54/p54_per_run.csv

Reported times and last-bit numeric values can vary across environments.
