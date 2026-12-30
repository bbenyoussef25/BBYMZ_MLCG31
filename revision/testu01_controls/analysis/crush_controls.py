"""Verification and family-level summary of Crush logs (revision controls and archived runs), version 2.
Explicit checks per log: file name = generator header = every per-test header, 96 test executions, summary block
with CPU time, 140 reported statistics (= PVALS entries other than -1), exactly one ClosePairs mNP2 t = 2 summary row,
and that row is noncomputed according to the log's own detailed ClosePairs t = 2 output.
Outputs: crush_controls_output.txt (stdout), crush_ledger.csv (one row per log, checks),
crush_statistics.csv (one row per summary statistic: run, test index, name, raw p, class, direction, excluded).
usage: python3 crush_controls.py <new_log_dir> <archived_crush_dir>"""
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
    b = os.path.basename(f)[:-4]
    parts = b.split('_')
    if b.startswith('crush_'): _, s, P, i, a = parts
    else: _, s, P, i, a = parts
    return dict(src='new' if b.startswith('crush_') else 'archived', seed=s, P=int(P), i=int(i), a=a,
                label=f"{'new' if b.startswith('crush_') else 'archived'} a={a} seed={s} P={P} i={i}")
def parse(f):
    t = open(f).read(); rid = runid(f)
    gens = set(re.findall(r'MLCG a=(\d+) seed=(\d+) P=(\d+) i=(\d+)', t))
    want = (rid['a'], rid['seed'], str(rid['P']), str(rid['i']))
    blk = t.split('Summary results of Crush')[1] if 'Summary results of Crush' in t else ''
    nstat = int(re.search(r'Number of statistics:\s+(\d+)', blk).group(1)) if blk else -1
    cpu = (re.search(r'Total CPU time:\s+(\S+)', blk) or [None, ''])[1] if blk else ''
    rows = []
    if blk:
        for L in blk.split('-----\n', 1)[1].split('All other')[0].splitlines():
            m = re.match(r'\s*(\d+)\s+(.*?)\s{2,}(\S.*?)\s*$', L)
            if m: rows.append((int(m.group(1)), m.group(2).strip(), m.group(3).strip()))
    pv = re.search(r'^PVALS\t(.*)$', t, re.M)
    pvn = sum(1 for x in pv.group(1).split('\t') if not x.endswith('=-1')) if pv else None
    mnp2_rows = [r for r in rows if r[1] == 'ClosePairs mNP2, t = 2']
    cp = t.split('snpair_ClosePairs test:')[1].split('CPU time used')[0]
    detail_ok = (re.search(r't = 2,', cp) is not None) and ('mNP2' not in cp) and \
                (re.search(r'Number of jumps of Y\s*:\s*0\b', cp) is not None) and ('N <= 0' in cp)
    excl = len(mnp2_rows) == 1 and mnp2_rows[0][2].replace(' ', '') == 'eps' and detail_ok
    checks = dict(header_match=(gens == {want}), executions=t.count('\nHOST ='), summary=bool(blk and cpu),
                  nstat=nstat, pvals_reported=pvn, mnp2_summary_rows=len(mnp2_rows), mnp2_detail_noncomputed=detail_ok, mnp2_excluded=excl)
    return rid, checks, cpu, rows
runs = []
for f in sorted(glob.glob(os.path.join(NEW, 'crush_*.txt'))) + sorted(glob.glob(os.path.join(OLD, 'c_*.txt'))):
    rid, ck, cpu, rows = parse(f)
    stats = []
    for n, name, raw in rows:
        p = pval(raw); ex = ck['mnp2_excluded'] and name == 'ClosePairs mNP2, t = 2'
        stats.append(dict(run=rid['label'], test=n, statistic=name, p_raw=raw, p=p,
                          cls='excluded (noncomputed)' if ex else ('clear' if is_clear(raw, p) else 'suspicious'),
                          direction='p→0' if p < 0.5 else 'p→1'))
    runs.append((rid, ck, cpu, stats))
with open('crush_ledger.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['run', 'header_match', 'test_executions', 'summary_with_cpu', 'reported_statistics', 'pvals_reported',
                                    'mnp2_t2_summary_rows', 'mnp2_t2_detail_noncomputed', 'mnp2_t2_excluded', 'computed_statistics', 'clear', 'suspicious', 'cpu'])
    for rid, ck, cpu, st in runs:
        w.writerow([rid['label'], ck['header_match'], ck['executions'], ck['summary'], ck['nstat'], ck['pvals_reported'], ck['mnp2_summary_rows'],
                    ck['mnp2_detail_noncomputed'], ck['mnp2_excluded'], ck['nstat'] - int(ck['mnp2_excluded']),
                    sum(s['cls'] == 'clear' for s in st), sum(s['cls'] == 'suspicious' for s in st), cpu])
with open('crush_statistics.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['run', 'test', 'statistic', 'p_raw', 'p', 'cls', 'direction']); w.writeheader()
    for _, _, _, st in runs: w.writerows(st)
print(open('crush_ledger.csv').read())
def fam(name): n = name.split(',')[0].strip(); return 'ClosePairs' if n.startswith('ClosePairs ') else n
print('Selected families, every summary statistic (test index: raw p, class):')
for rid, ck, cpu, st in runs:
    sel = [f"#{s['test']} {s['statistic']}: {s['p_raw']} [{s['cls']}]" for s in st if fam(s['statistic']) in ('Gap', 'Permutation', 'CollisionPermut') or s['statistic'].startswith('CollisionOver, t = 20')]
    print(f"  {rid['label']}: " + ('; '.join(sel) if sel else 'none outside [0.001, 0.999]'))
print('\nClear failures by family:')
fams = sorted({fam(s['statistic']) for _, _, _, st in runs for s in st})
for rid, ck, cpu, st in runs:
    c = collections.Counter(fam(s['statistic']) for s in st if s['cls'] == 'clear')
    print(f"  {rid['label']}: " + ', '.join(f"{k} {c[k]}" for k in fams if c[k]))
