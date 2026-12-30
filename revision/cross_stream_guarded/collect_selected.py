import csv,re,itertools
from pathlib import Path
D=Path(__file__).resolve().parent
rows=[]
for s,k,t in itertools.product(range(3),[0,19],range(1,11)):
 p=D/'selected_runs'/f'sc_{s}_{k}_{t}.txt'; a=p.read_text()
 assert 'ALLOCATION EXCEEDED' not in a,p
 vals=re.search(r'^RESULTS\t(.+)$',a,re.M)[1].split('\t')
 counts=[int(x) for x in re.search(r'^COUNTS (.+)$',a,re.M)[1].split()]
 assert len(counts)==16 and max(counts)<=(6499999 if s==0 else 6500000)
 for v in vals:
  name,pv=v.rsplit('=',1);pv=float(pv)
  status='clear' if pv<1e-10 or pv>1-1e-10 else 'suspicious' if pv<.001 or pv>.999 else 'ordinary'
  rows.append([s,k,t,name,pv,status,sum(counts),max(counts)])
assert len(rows)==90
with open(D/'selected_smallcrush.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['scheme','replicate','test','statistic','p','classification','draws','max_rank_draws']);w.writerows(sorted(rows,key=lambda x:(x[0],x[1],str(x[2]))))
for s,k in itertools.product(range(3),[0,19]):
 g=[x for x in rows if x[:2]==[s,k]]
 print(s,k,'clear',sum(x[5]=='clear' for x in g),'suspicious',sum(x[5]=='suspicious' for x in g),'max per rank',max(x[7] for x in g))
