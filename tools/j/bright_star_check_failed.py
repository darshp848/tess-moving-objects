import sys, json, requests, numpy as np, io
sys.path.insert(0,'/home/user/run')
from search.load import get_wcs
w=get_wcs(json.load(open('/home/user/run/data/small/s0039_1_3/meta.json')))
ra,dec=map(float,w.all_pix2world([[97.95,166.68]],0)[0]); print('Ixion place',ra,dec)
r=requests.get('https://vizier.cds.unistra.fr/viz-bin/asu-tsv',params={'-source':'I/355/gaiadr3','-c':f'{ra:.5f} {dec:+.5f}','-c.rm':'25','-out':'RA_ICRS DE_ICRS Gmag'.replace(' ',','),'Gmag':'<9','-out.max':'80','-out.form':'|'},timeout=40); L=[l.split('\t') for l in r.text.splitlines() if l and not l.startswith('#')][3:]
print(r.status_code, r.text[-600:]) if not any(len(l)==3 for l in L) else None
S=np.array([[float(v) for v in l] for l in L if len(l)==3]); p=w.all_world2pix(S[:,:2],0); o=np.argsort(np.hypot(p[:,0]-98,p[:,1]-167))
for i in o[:10]: print('G %.2f x %.1f y %.1f'%(S[i,2],*p[i]))
json.dump(1,sys.stdout)
