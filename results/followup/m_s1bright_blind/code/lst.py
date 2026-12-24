import pandas as pd,numpy as np,re,json
from net import get
d=pd.read_csv('places.csv'); out={}
for k,g in d.groupby('image'):
    ra,de=g.ra_deg.mean(),g.dec_deg.mean(); 
    t=get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer='ls-dr10')).text
    open(f'exp_{k}.html','w').write(t)
    L=sorted(set(re.findall(r'/viewer/ccd/ls-dr10/(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6})',t)))
    out[k]=dict(ra=ra,de=de,L=L); print(k,len(L),[l for l in L if l[1]==k],flush=True)
json.dump(out,open('lists.json','w'))
