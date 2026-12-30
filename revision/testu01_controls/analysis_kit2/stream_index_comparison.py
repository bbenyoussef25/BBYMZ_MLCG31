"""Statistic-level comparison of stream i = 1 with stream i = P (seed 123) for P = 4, 16, 64, 256, Crush and BigCrush.
Inputs: the flagged-entry tables written by crush_controls.py and bigcrush_controls.py for the first-kit controls
(P = 16, i = 1) and for the second kit (P = 4, 64, 256, i = 1), each of which also contains the archived i = P runs.
usage: python3 stream_index_comparison.py <crush_stats_kit1> <bigcrush_stats_kit1> <crush_stats_kit2> <bigcrush_stats_kit2>"""
import sys, csv
import pandas as pd
c1, b1, c2, b2 = [pd.read_csv(f) for f in sys.argv[1:5]]
rows = []
for bat, frames in [('Crush', (c1, c2)), ('BigCrush', (b1, b2))]:
    d = pd.concat(frames).drop_duplicates()
    for P in (4, 16, 64, 256):
        ra, rb = f'archived a=62089911 seed=123 P={P} i={P}', f'new a=62089911 seed=123 P={P} i=1'
        def clear(r): return {(t, s, dr) for t, s, dr, c in d[d.run == r][['test', 'statistic', 'direction', 'cls']].values if c == 'clear'}
        def look(r, t, s):
            x = d[(d.run == r) & (d.test == t) & (d.statistic == s)]
            return f"{x.p_raw.iloc[0]} ({x.cls.iloc[0]})" if len(x) else 'not flagged'
        A, B = clear(ra), clear(rb)
        diffs = [('i = P only', t, s, dr, look(rb, t, s)) for t, s, dr in sorted(A - B)] + \
                [('i = 1 only', t, s, dr, look(ra, t, s)) for t, s, dr in sorted(B - A)]
        rows.append(dict(battery=bat, P=P, clear_iP=len(A), clear_i1=len(B), common=len(A & B),
                         differences='; '.join(f"{w}: #{t} {s} {dr}, other stream {o}" for w, t, s, dr, o in diffs) or 'none'))
w = csv.DictWriter(open('stream_index_comparison.csv', 'w', newline=''), fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print(r)
