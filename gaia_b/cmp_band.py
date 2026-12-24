"""Objects of my band search against A's share (phase 0) and A's whole-mission table. usage: cmp_band.py A_true_sky.csv"""
import json,re,sys,pandas as pd
R=[json.loads(l) for l in open('gaia_b/results/band_true.jsonl')];m={}
for r in R:
    for a in r['known']:
        if a[0] not in m or a[3]>m[a[0]][3]: m[a[0]]=a
A={a[0] for a in json.load(open('gaia_b/results/share_ph0_names.json'))['known']};t=pd.read_csv(sys.argv[1],keep_default_na=False,dtype=str);p=t[t.fails.isin(['','r'])];K=set()
norm=lambda s:re.sub(r'[\s-]+','',s)
for x in list(p.jpl_name)+list(p.gaia_tag):
    for q in re.split(r'[/()]',x):
        q=q.strip()
        if q: K.add(norm(q)); K.add(norm(q.split()[0]))
def ina(n):
    d=re.search(r'\(([^)]*)\)',n);return (d and norm(d[1]) in K) or n.split()[0] in K
o=[a for n,a in m.items() if n not in A];z=[a for a in o if not ina(a[0])]
print('A rows',len(t),'passing (distance rule left out)',len(p));print('B objects',len(m),'| A share',len(A),'| both',len(set(m)&A),'| only B against the share',len(o),'| of these also not in A whole mission',len(z),'| at r>=5.6',sum(a[1]>=5.6 for a in z))
print(sorted(z,key=lambda a:-a[1])[:14]);print('sanity: share of B objects matched in A whole mission',sum(ina(n) for n in m)/len(m))
