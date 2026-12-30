# Clearance decision (28 December 2026)

- The 12 control logs are complete and verified (headers, test executions, summaries, CPU times, PVALS counts).
  The six Crush logs are byte-identical to the closed Crush archive (BYZ_rev_crush_raw_logs_v1).
- The noncomputed ClosePairs mNP2 field is excluded from both Crush and BigCrush counts. Numerators and denominators are
  corrected. The as-reported counts remain in `analysis/bigcrush_ledger.csv` and are not primary results.
- Corrected BigCrush clear failures / computed statistics (archived runs): original a 54/152, P = 4 59/152, P = 16 56/154,
  P = 64 60/152, P = 256 59/152, 16,807 55/152, 48,271 59/152. New controls: serial second seed 54/152, P = 16 i = 1 58/154,
  P = 16 second seed 59/154, P = 32 61/152, P = 79 59/152, P = 145 54/152. Suspicious counts are unchanged.
- Interpretation: Gap (Crush) and WeightDistrib (BigCrush) failures occur in every half-period run and in no full-period run,
  consistent with increased cycle repetition. Other families (for example CollisionPermut) occur at both periods, consistent
  with multiplier-dependent properties. The controls do not isolate lattice quality, period, or starting state as individual
  causes. The spectral analysis independently establishes the poorer lattice quality of the examined leap multipliers.
- No further TestU01 runs are required.

## Addendum, 28 December 2026: stream i = 1 for P = 4, 64, 256

- Six additional logs verified with the same checks and rules (see `reports/BYZ_Bioeng_stream_i1_controls_verification.docx`).
- Corrected BigCrush clear failures / computed statistics: P = 4, i = 1 60/152, P = 64, i = 1 61/152, P = 256, i = 1 59/152.
  Crush: 42/141, 43/139, 38/139.
- Streams i = 1 and i = P share 42, 42, and 37 clear Crush failures and 59, 59, and 57 clear BigCrush failures, and every
  statistic that failed clearly for one stream was at least suspicious for the other. The Gap, WeightDistrib, CollisionPermut,
  and run-of-bits patterns are the same at both stream indices. The interpretation above is unchanged.
- Author decisions recorded the same day: no prespecification claim for the ±1% margin (the archive documents its first use
  on 31 October 2026 and its unchanged use afterwards), and the choice of i = P is described without a claimed motive.
