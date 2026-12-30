"""Verification and family-level summary of BigCrush logs (revision controls and archived runs), parser version 2b.
Same explicit checks as crush_controls.py version 2, for BigCrush: file name = generator header = every per-test header,
106 test executions, summary block with CPU time, reported statistics = PVALS entries other than -1, and the
ClosePairs mNP2 t = 3 summary row. That row is classified as noncomputed only if the log has exactly one such row with
p = eps and the detailed ClosePairs t = 3 output prints no mNP2 statistic, reports zero jumps of Y, and carries the
Anderson-Darling "N <= 0" warning (the same rule as for Crush t = 2). mNP2 rows at other t are kept when the detailed
output prints the statistic (for example t = 16 for P = 16).
Counts are given on two bases: as originally reported (noncomputed row counted, as in the submitted Tables 4, 6, 7)
and corrected (noncomputed row excluded, as for Crush).
Outputs: bigcrush_ledger.csv, bigcrush_statistics.csv (flagged summary entries only, p outside [0.001, 0.999]).
usage: python3 bigcrush_controls.py <new_log_dir> <archived_report_dir>"""
import re, glob, os, sys, csv, collections
NEW, OLD = sys.argv[1], sys.argv[2]
CLEAR = 1e-10
def pval(ps):
    ps = ps.replace(' ', '')
    if ps == 'eps': return 0.0
    if ps == '1-eps1': return 1.0
    if ps.startswith('1-'): return 1 - float(ps[2:])
    return float(ps)
def is_clear(raw, p):
    s = raw.replace(' ', '')
    if s in ('eps', '1-eps1'): return True
    if s.startswith('1-'): return float(s[2:]) < CLEAR
    return p < CLEAR
def runid(f):
    b = os.path.basename(f)[:-4]; src = 'new' if b.startswith('bigcrush_') else 'archived'
    _, s, P, i, a = b.split('_')
    return dict(src=src, seed=s, P=int(P), i=int(i), a=a, label=f"{src} a={a} seed={s} P={P} i={i}")
def closepairs_blocks(t):
    out = {}
    for blk in t.split('snpair_ClosePairs test:')[1:]:
        body = blk.split('CPU time used')[0]
        m = re.search(r't =\s*(\d+),', body)
        if m: out[int(m.group(1))] = body
    return out
def parse(f):
    t = open(f).read(); rid = runid(f)
    gens = set(re.findall(r'MLCG a=(\d+) seed=(\d+) P=(\d+) i=(\d+)', t))
    want = (rid['a'], rid['seed'], str(rid['P']), str(rid['i']))
    blk = t.split('Summary results of BigCrush')[1] if 'Summary results of BigCrush' in t else ''
    nstat = int(re.search(r'Number of statistics:\s+(\d+)', blk).group(1)) if blk else -1
    cpu = re.search(r'Total CPU time:\s+(\S+)', blk).group(1) if blk else ''
    rows = []
    for L in blk.split('-----\n', 1)[1].split('All other')[0].splitlines():
        m = re.match(r'\s*(\d+)\s+(.*?)\s{2,}(\S.*?)\s*$', L)
        if m: rows.append((int(m.group(1)), m.group(2).strip(), m.group(3).strip()))
    pv = re.search(r'^PVALS\t(.*)$', t, re.M)
    pvn = sum(1 for x in pv.group(1).split('\t') if not x.endswith('=-1')) if pv else None
    cps = closepairs_blocks(t); c3 = cps.get(3, '')
    det3 = bool(c3) and ('mNP2' not in c3) and (re.search(r'Number of jumps of Y\s*:\s*0\b', c3) is not None) and ('N <= 0' in c3)
    r3 = [r for r in rows if r[1] == 'ClosePairs mNP2, t = 3']
    excl = len(r3) == 1 and r3[0][2].replace(' ', '') == 'eps' and det3
    other_mnp2 = [r for r in rows if r[1].startswith('ClosePairs mNP2') and r[1] != 'ClosePairs mNP2, t = 3']
    other_ok = all(('mNP2' in cps.get(int(re.search(r't = (\d+)', r[1]).group(1)), '')) for r in other_mnp2)
    ck = dict(header_match=(gens == {want}), executions=t.count('\nHOST ='), summary=bool(blk and cpu), nstat=nstat, pvals_reported=pvn,
              mnp2_t3_rows=len(r3), mnp2_t3_detail_noncomputed=det3, mnp2_t3_excluded=excl,
              other_mnp2_rows=len(other_mnp2), other_mnp2_printed_in_detail=other_ok)
    return rid, ck, cpu, rows
FAM = {'SerialOver': 'SerialOver, BirthdaySpacings, Gap', 'BirthdaySpacings': 'SerialOver, BirthdaySpacings, Gap', 'Gap': 'SerialOver, BirthdaySpacings, Gap'}
def fam(name):
    n = name.split(',')[0].strip()
    if n.startswith('ClosePairs '): return 'ClosePairs'
    return n
runs = []
for f in sorted(glob.glob(os.path.join(NEW, 'bigcrush_*.txt'))) + sorted(glob.glob(os.path.join(OLD, 'bc_*.txt'))):
    rid, ck, cpu, rows = parse(f); st = []
    for n, name, raw in rows:
        p = pval(raw); ex = ck['mnp2_t3_excluded'] and name == 'ClosePairs mNP2, t = 3'
        st.append(dict(run=rid['label'], test=n, statistic=name, p_raw=raw, p=p,
                       cls='noncomputed (zero-initialized)' if ex else ('clear' if is_clear(raw, p) else 'suspicious'),
                       direction='p→0' if p < 0.5 else 'p→1'))
    runs.append((rid, ck, cpu, st))
with open('bigcrush_ledger.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['run', 'header_match', 'test_executions', 'summary_with_cpu', 'reported_statistics', 'pvals_reported', 'mnp2_t3_rows',
                'mnp2_t3_detail_noncomputed', 'mnp2_t3_noncomputed', 'other_mnp2_rows', 'other_mnp2_printed_in_detail',
                'clear_as_reported', 'reported_basis', 'clear_corrected', 'computed_basis', 'suspicious', 'cpu'])
    for rid, ck, cpu, st in runs:
        nc = sum(s['cls'].startswith('noncomputed') for s in st); cl = sum(s['cls'] == 'clear' for s in st)
        w.writerow([rid['label'], ck['header_match'], ck['executions'], ck['summary'], ck['nstat'], ck['pvals_reported'], ck['mnp2_t3_rows'],
                    ck['mnp2_t3_detail_noncomputed'], ck['mnp2_t3_excluded'], ck['other_mnp2_rows'], ck['other_mnp2_printed_in_detail'],
                    cl + nc, ck['nstat'], cl, ck['nstat'] - nc, sum(s['cls'] == 'suspicious' for s in st), cpu])
with open('bigcrush_statistics.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['run', 'test', 'statistic', 'p_raw', 'p', 'cls', 'direction']); w.writeheader()
    for _, _, _, st in runs: w.writerows(st)
print(open('bigcrush_ledger.csv').read())
fams = ['SerialOver', 'BirthdaySpacings', 'Gap', 'CollisionOver', 'ClosePairs', 'CouponCollector', 'Permutation', 'CollisionPermut', 'MaxOft',
        'WeightDistrib', 'SumCollector', 'LempelZiv', 'Fourier3', 'PeriodsInStrings', 'Run of bits', 'Run', 'SimpPoker', 'HammingCorr', 'GCD']
print('Clear failures by family (corrected basis), with directions:')
for rid, ck, cpu, st in runs:
    c = collections.Counter(fam(s['statistic']) for s in st if s['cls'] == 'clear'); dr = collections.defaultdict(set)
    for s in st:
        if s['cls'] == 'clear': dr[fam(s['statistic'])].add(s['direction'])
    extra = sorted(set(c) - set(fams))
    print(f"  {rid['label']}: " + ', '.join(f"{k} {c[k]}{''.join(sorted(dr[k]))}" for k in fams + extra if c[k]))
print('\nSelected families, flagged statistics (test index: raw p, class):')
for rid, ck, cpu, st in runs:
    sel = [f"#{s['test']} {s['statistic']}: {s['p_raw']} [{s['cls']}]" for s in st if fam(s['statistic']) in
           ('WeightDistrib', 'CollisionPermut', 'Run of bits', 'CouponCollector', 'Permutation', 'SumCollector') or s['statistic'].startswith('CollisionOver, t = 21')]
    print(f"  {rid['label']}: " + '; '.join(sel))
print('\nSuspicious outcomes:')
for rid, ck, cpu, st in runs:
    print(f"  {rid['label']}: " + '; '.join(f"#{s['test']} {s['statistic']} ({s['p_raw']})" for s in st if s['cls'] == 'suspicious'))
