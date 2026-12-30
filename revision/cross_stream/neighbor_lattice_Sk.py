# Spectral figures S_k (k = 2..8) of alpha = a^L mod m for L = 1.95e6 (P = 54 block length), added to xstream_spectral.json.
# Run from revision/cross_stream inside the repository (uses ../../spectral/spec.py, exact LLL).
import sys,json
sys.path.insert(0,'../../spectral')
import spec
m=2**31-1;a=62089911
al=pow(a,1950000,m)
s=[spec.S(al,t) for t in range(2,9)]
print(al,s,min(s[:5]))
d=json.load(open('xstream_spectral.json'))
d.pop("alpha=a^L, L=1.6e6 (P=54 study)",None)
d["alpha=a^L, L=1.95e6 (P=54 study)"]={"mult":al,"S":s,"min26":min(s[:5])}
json.dump(d,open('xstream_spectral.json','w'),indent=1)
