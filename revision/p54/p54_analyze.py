import glob,os,math,csv,numpy as np
from scipy import stats
R='./runs'; L=1950000; P=54
ARMS=['leap','block','mrg','serialb']
runs={a:[] for a in ARMS}
for a in ARMS:
  for k in range(20):
    d=f'{R}/{a}/rep{k}'; f=open(d+'/run_summary.dat').read().split()
    g=np.loadtxt(d+'/growth.dat',comments='#'); days,cov=g[:,1],g[:,3]
    r=dict(rep=k,steps=int(f[6]),Tc=float(f[7]),dmax=int(f[9]),dsum=int(f[11]),R=float(f[12]),ovr=f[13],
       div=np.array(f[15:21],float),mig=np.array(f[21:27],float),
       t50=float(np.interp(.5,cov,days)),t90=float(np.interp(.9,cov,days)))
    runs[a].append(r)
out=open('p54_per_run.csv','w',newline='');w=csv.writer(out)
w.writerow(['arm','rep','P','steps','T_conf_days','t50_days','t90_days','R','max_draws_per_proc','total_draws','overrun']+[f'div_{x}' for x in 'ENWSUD']+[f'mig_{x}' for x in 'ENWSUD'])
for a in ARMS:
  for r in runs[a]: w.writerow([a,r['rep'],P,r['steps'],r['Tc'],f"{r['t50']:.4f}",f"{r['t90']:.4f}",r['R'],r['dmax'],r['dsum'],r['ovr']]+list(map(int,r['div']))+list(map(int,r['mig'])))
out.close()
def v(a,m): return np.array([r[m] for r in runs[a]])
print('arm   Tc mean sd | t50 | t90 | R | max draws/proc (frac L) | max total')
for a in ARMS:
  print(a, *[f'{v(a,m).mean():.4f}±{v(a,m).std(ddof=1):.4f}' for m in ['Tc','t50','t90','R']], v(a,'dmax').max(), f"{v(a,'dmax').max()/L:.4f}", v(a,'dsum').max(), f"{v(a,'dsum').max()/(P*L):.4f}", set(v(a,'ovr')))
def welch(x,y):
  va,vb=x.var(ddof=1)/len(x),y.var(ddof=1)/len(y);se=math.sqrt(va+vb)
  df=(va+vb)**2/(va**2/(len(x)-1)+vb**2/(len(y)-1));d=x.mean()-y.mean();return d,se,df
res=[]
print('\nvs serialb: diff% [90% CI] Welch p, TOST p (±1% ref mean), paired TOST p (MLCG)')
pairs=[(a,'serialb') for a in ['leap','block','mrg']]+[('leap','block'),('leap','mrg'),('block','mrg')]
for a,b in pairs:
  for m in ['Tc','t50','t90']:
    x,y=v(a,m),v(b,m); ref=v('serialb',m).mean(); delta=0.01*ref
    d,se,df=welch(x,y); t=stats.t.ppf(.95,df)
    p=2*stats.t.sf(abs(d/se),df)
    tost=max(1-stats.t.cdf((d+delta)/se,df),stats.t.cdf((d-delta)/se,df))
    pp=''
    if 'mrg' not in (a,b):
      dd=x-y; n=len(dd); s=dd.std(ddof=1)/math.sqrt(n)
      pt=max(1-stats.t.cdf((dd.mean()+delta)/s,n-1),stats.t.cdf((dd.mean()-delta)/s,n-1)); pp=f'{pt:.2e}'
    res.append([a,b,m,100*d/ref,100*(d-t*se)/ref,100*(d+t*se)/ref,p,tost,pp])
    print(f'{a:6s}-{b:7s} {m:4s} {100*d/ref:+.3f}% [{100*(d-t*se)/ref:+.3f}, {100*(d+t*se)/ref:+.3f}] p={p:.3f} TOST={tost:.1e} paired={pp}')
with open('p54_tests.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(['A','B','metric','diff_pct_of_ref','ci90_lo','ci90_hi','welch_p','tost_p','paired_tost_p']);w.writerows(res)
print('\nDirections (per-run fractions, % excess over 1/6; pooled):')
for a in ARMS:
  D=np.array([r['div'] for r in runs[a]]);M=np.array([r['mig'] for r in runs[a]])
  fd=D.sum(0)/D.sum();fm=M.sum(0)/M.sum()
  ew=lambda F:(F[[0,2]].sum()/F[[1,3]].sum()-1)*100; hv=lambda F:(F[:4].sum()/2/F[4:].sum()*1-1)*100
  print(a,'div dev max %.3f%%'%(100*np.max(np.abs(fd*6-1))),'motion axis shares x,y,z excess %%:',' '.join(f'{(fm[[0,2]].sum()*3-1)*100:+.3f} {(fm[[1,3]].sum()*3-1)*100:+.3f} {(fm[[4,5]].sum()*3-1)*100:+.3f}'.split()), 'EWvsNS %.3f'%ew(fm),'HvsV %.3f'%hv(fm))
for kind in ['div','mig']:
  for j,dn in enumerate('ENWSUD'):
    g=[np.array([r[kind][j]/r[kind].sum() for r in runs[a]]) for a in ARMS]
    H,p=stats.kruskal(*g)
    print(kind,dn,'KW p=%.3f adj=%.3f'%(p,min(1,6*p)),end='; ')
  print()
for a in ARMS:
  x=v(a,'Tc'); print(a,'Tc sd',round(x.std(ddof=1),4))
print('Brown-Forsythe Tc', stats.levene(*[v(a,'Tc') for a in ARMS],center='median'))
