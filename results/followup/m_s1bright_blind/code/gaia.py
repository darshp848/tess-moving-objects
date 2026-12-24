# Gaia DR3 stars around each field centre from VizieR
import json,numpy as np
from net import get
L=json.load(open('lists.json')); out={}
for k,q in L.items():
    r=get('https://vizier.cds.unistra.fr/viz-bin/asu-tsv',{'-source':'I/355/gaiadr3','-c':f"{q['ra']:.5f} {q['de']:+.5f}",'-c.rm':'3.5','-out':'RA_ICRS,DE_ICRS,pmRA,pmDE,Gmag','-out.max':'5000'},timeout=60).text
    R=[]
    for l in r.splitlines():
        p=l.split('\t')
        try: R.append([float(z) if z.strip() else np.nan for z in p[:5]])
        except ValueError: continue
    R=[z for z in R if len(z)==5]; out[k]=R; print(k,len(R),R[:1],flush=True)
json.dump(out,open('gaia.json','w'))
