from pathlib import Path
import itertools, numpy as np, pandas as pd
from scipy.stats import t
from math import sqrt
D=Path(__file__).resolve().parent
root=D/'AppliedSciences_code_and_results/5_directional_statistics_KS/results'
studies={'E210':'results_0.01pct_210cells','E2097':'results_0.1pct_2097cells','M210':'results_mpi_0.01pct_210cells'}
rows=[]
for study,path in studies.items():
 d=pd.read_csv(root/path/'per_run.csv')
 assert len(d)==(80 if study=='M210' else 100)
 ref='serial' if study=='M210' else 'serialb'
 arms=['leap','block','mrg',ref]
 primary=set(tuple(sorted(p)) for p in itertools.combinations(arms,2))
 if study!='M210':primary.add(tuple(sorted(['serial','serialb'])))
 allpairs=list(itertools.combinations(d.arm.unique(),2))
 for arm in d.arm.unique():assert list(sorted(d[d.arm==arm].rep))==list(range(20))
 for a,b in allpairs:
  primaryflag=tuple(sorted([a,b])) in primary
  pairflag='mrg' not in (a,b)
  if not (primaryflag or pairflag):continue
  # put main reference second when present; for seeding put balanced second
  if a==ref:a,b=b,a
  for metric in ['T_conf_days','t50_days','t90_days']:
   A=d[d.arm==a].sort_values('rep')[metric].to_numpy()
   B=d[d.arm==b].sort_values('rep')[metric].to_numpy()
   R=d[d.arm==ref].sort_values('rep')[metric].to_numpy()
   m=R.mean(); delta=.01*m; diff=A.mean()-B.mean()
   va=A.var(ddof=1)/20;vb=B.var(ddof=1)/20
   for method in (['Welch'] if primaryflag else [])+(['paired'] if pairflag else []):
    if method=='Welch':se=sqrt(va+vb);df=(va+vb)**2/(va**2/19+vb**2/19)
    else:se=np.std(A-B,ddof=1)/sqrt(20);df=19
    q=t.ppf(.95,df);lo=(diff-q*se)/m*100;hi=(diff+q*se)/m*100
    p=max(t.sf((diff+delta)/se,df),t.cdf((diff-delta)/se,df))
    rows.append([study,a,b,metric,method,primaryflag,m,delta,diff,100*diff/m,se,df,lo,hi,p])
out=pd.DataFrame(rows,columns='study arm_a arm_b metric method primary reference_mean margin_days diff_days diff_pct se_days df ci90_low_pct ci90_high_pct tost_p'.split())
out['bonferroni_global_method']=out.groupby('method')['tost_p'].transform(lambda s:np.minimum(1,len(s)*s))
out.to_csv(D/'equivalence.csv',index=False)
for (method,study),g in out.groupby(['method','study']):
 print(method,study,len(g),'min lower',g.ci90_low_pct.min(),'max upper',g.ci90_high_pct.max(),'max p',g.tost_p.max(),'max adjusted',g.bonferroni_global_method.max(),'max abs effect',g.diff_pct.abs().max())
 print(g.loc[g.ci90_low_pct.idxmin(),['arm_a','arm_b','metric','ci90_low_pct','ci90_high_pct']].to_dict())
 print(g.loc[g.ci90_high_pct.idxmax(),['arm_a','arm_b','metric','ci90_low_pct','ci90_high_pct']].to_dict())
print('refs comparisons')
print(out[(out.method=='Welch')&(out.metric=='T_conf_days')].to_string(index=False))
