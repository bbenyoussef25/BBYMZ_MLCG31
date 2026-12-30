# TestU01 control runs (revision 1, two kits)

Six control configurations, each run with Crush and BigCrush (TestU01 1.2.3, laptop "Benyoussef", gcc 15.2.0, 27 December 2026):
serial generator with a second seed (987654321), P = 16 stream i = 1, P = 16 stream i = 16 with the second seed, and the
leaped streams i = P for P = 32 (half period), 79 and 145 (full period, poorer lattices). All use a = 62,089,911.

- `raw_logs/`: the 12 logs, unmodified, with `jobs.txt` and `progress.log`, from
  BYZ_rev_testu01_results_20261227_2328.tar.gz (SHA-256 be15647db6c1c05e76cb419ebae17d41c8e971f5351005f960e533eb2dc24da7).
  The individual process exit codes were not recorded; progress.log records the start and finish of every job.
- `kit/`: the driver programs and the run script used (`run_revision.sh`).
- `analysis/`: parsers with explicit log checks (`crush_controls.py` version 2, `bigcrush_controls.py` version 2b), per-log ledgers,
  flagged-entry tables (p outside [0.001, 0.999] only, not every computed statistic), and text outputs.
  `bigcrush_ledger.csv` keeps both the as-reported and the corrected clear counts and denominators.
- `reports/`: the Crush and BigCrush verification reports.

Counting rule (adopted 28 December 2026): the noncomputed ClosePairs mNP2 value (t = 2 in Crush, t = 3 in BigCrush; p = eps in
the summary, zero jumps and no mNP2 statistic in the detailed output) is excluded from both batteries. Computed statistics:
Crush 139 (141 for P = 4), BigCrush 152 (154 for P = 16). The genuine mNP2 statistics at t = 16 of the P = 16 BigCrush runs are kept.

Regeneration (from this folder, Python 3):

    cd analysis
    python3 crush_controls.py    ../raw_logs ../../../testu01/crush             > crush_controls_output.txt
    python3 bigcrush_controls.py ../raw_logs ../../../testu01/bigcrush/reports  > bigcrush_controls_output.txt

Both commands rewrite the ledgers and flagged-entry tables in `analysis/` and reproduce them byte for byte.

## Second kit: stream i = 1 for P = 4, 64, 256 (28 December 2026)

Crush and BigCrush for stream i = 1, seed 123, with the same drivers (`../kit`, byte-identical to the archived
`testu01/crush/crush.c` and `testu01/bigcrush/bigcrush.c`), TestU01 1.2.3, and the same parsers and rules.

- `raw_logs_kit2/`: the six logs with `jobs.txt` and `progress.log`, from BYZ_rev2_testu01_results_20261228_0422.tar.gz
  (SHA-256 122cf5bcdd5019452eded7968bd361515d689465c08c37c59b18ef8ab8fc4e08).
- `kit2/`: run script and README of the second kit.
- `analysis_kit2/`: ledgers, flagged-entry tables, and outputs of the two parsers for these logs, and
  `stream_index_comparison.py` with `stream_index_comparison.csv` (statistic-level comparison of i = 1 with i = P for
  P = 4, 16, 64, 256).

Regeneration:

    cd analysis_kit2
    python3 ../analysis/crush_controls.py    ../raw_logs_kit2 ../../../testu01/crush             > crush_rev2_output.txt
    python3 ../analysis/bigcrush_controls.py ../raw_logs_kit2 ../../../testu01/bigcrush/reports  > bigcrush_rev2_output.txt
    python3 stream_index_comparison.py ../analysis/crush_statistics.csv ../analysis/bigcrush_statistics.csv crush_statistics.csv bigcrush_statistics.csv
