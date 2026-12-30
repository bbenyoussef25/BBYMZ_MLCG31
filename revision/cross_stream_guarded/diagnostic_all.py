import subprocess,itertools,csv,sys
import numpy as np
from scipy.stats import chi2, t
from math import gcd, sqrt
from pathlib import Path
BASE=Path(__file__).resolve().parent
P=16; N=262144; M=2147483647; A=62089911; L=6500000
rows=[]
for scheme,b in [('leaping',0),('block splitting',1),('MRG32k3a',2)]:
 for k in [0,1,9,19]:
  z=np.frombuffer(subprocess.check_output([str(BASE/'mrg_streams'),str(k),str(N)] if b==2 else [str(BASE/'streams'),str(b),str(k),str(N)]),dtype=np.uint32).reshape(P,N)
  modulus=4294967088 if b==2 else M
  # independently verify first and final actual values against modular exponent
  seed=123*pow(A,k*P*L,M)%M
  inc=1 if b else P
  for i in range(P):
   off=i*(L if b else 1)
   if b!=2: assert z[i,0]==seed*pow(A,off+inc,M)%M and z[i,-1]==seed*pow(A,off+N*inc,M)%M
  for lag in [-1,0,1]:
   x=z[:,max(0,-lag):N-max(0,lag)]
   y=z[:,max(0,lag):N-max(0,-lag)]
   q=len(x[0])
   xx=x.astype(np.float64); yy=y.astype(np.float64)
   xx-=xx.mean(1)[:,None]; yy-=yy.mean(1)[:,None]
   xx/=np.linalg.norm(xx,axis=1)[:,None]; yy/=np.linalg.norm(yy,axis=1)[:,None]
   corr=xx@yy.T
   xb=(x.astype(np.uint64)*16//modulus).astype(np.int32); yb=(y.astype(np.uint64)*16//modulus).astype(np.int32)
   for i,j in itertools.combinations(range(P),2):
    r=corr[i,j]; pr=2*t.sf(abs(r)*sqrt((q-2)/(1-r*r)),q-2)
    tbl=np.bincount(16*xb[i]+yb[j],minlength=256).reshape(16,16)
    expected=np.outer(tbl.sum(1),tbl.sum(0))/q
    stat=np.sum((tbl-expected)**2/expected); pc=chi2.sf(stat,225)
    # relation across same or neighboring round; use nonnegative exponent modulo base period
    offset=(j-i)*(L if b else 1)+lag*inc
    mul=pow(A,offset%(M-1),M)
    match=np.count_nonzero((x[i].astype(np.uint64)*mul)%M==y[j]) if b!=2 else ''
    if b!=2: assert match==q
    else: mul=''
    rows.append([scheme,k,lag,i+1,j+1,q,r,pr,stat,pc,match,mul])
# Bonferroni per diagnostic across entire prespecified family
with open(BASE/'pair_diagnostics.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('scheme replicate lag i j n pearson p_pearson chi2 p_chi2 exact_matches multiplier pearson_bonferroni chi2_bonferroni'.split());w.writerows([r+[min(1,r[7]*len(rows)),min(1,r[9]*len(rows))] for r in rows])
for s in ['leaping','block splitting','MRG32k3a']:
 rr=[r for r in rows if r[0]==s];print(s,len(rr),'maxabsr',max(abs(r[6]) for r in rr),'minp pearson',min(r[7] for r in rr),'max chi2',max(r[8] for r in rr),'minp chi2',min(r[9] for r in rr),'adjusted counts',sum(r[7]*len(rows)<.05 for r in rr),sum(r[9]*len(rows)<.05 for r in rr),'exact',(sum(r[10] for r in rr if r[10]!='') if s!='MRG32k3a' else 'not applicable'),'n',sum(r[5] for r in rr))
