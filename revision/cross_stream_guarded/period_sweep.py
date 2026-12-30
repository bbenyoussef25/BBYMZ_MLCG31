from math import gcd
from pathlib import Path
import csv
T=2**31-2;a=62089911;m=T+1
with open(Path(__file__).resolve().parent/'leap_periods.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['P','gcd','period','A','cycles_approx_crush','cycles_approx_bigcrush','max_equal_allocation_L'])
 for p in range(1,257):
  g=gcd(T,p);t=T//g
  w.writerow([p,g,t,pow(a,p,m),2**35/t,2**38/t,T//p])
