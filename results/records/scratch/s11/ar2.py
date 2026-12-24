from env import *
from search import followup as f
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
h,S=pickle.load(open(SC/'orbit.pkl','rb')); C=f.Cloud(S,300,-130,130); mj0=C.T0-2400000.5
import requests,csv,io
out={};bad=[]
def one(d):
    ra,de,_,_=C.middle(mj0+d,'ztf')
    for k in range(8):
        try:
            r=requests.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci',params=dict(POS=f'{ra:.5f},{de:.5f}',ct='csv'),timeout=(10,60))
            if r.ok and 'obsjd' in r.text: return d,list(csv.DictReader(io.StringIO(r.text)))
        except requests.RequestException: pass
        import time; time.sleep(2+k)
    return d,None
with ThreadPoolExecutor(4) as p:
    for d,L in p.map(one,np.arange(-95,125,4.)):
        if L is None: bad.append(d); continue
        for x in L:
            j=float(x['obsjd'])-2400000.5
            if abs(j-mj0-d)<=2.01 and int(x['infobits'])<33554432:
                im=f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_o_q{x['qid']}_sciimg.fits"; out[im]=dict(archive='ztf',image=im,mjd=j,day=j-mj0,filt=x['filtercode'],exptime=float(x['exptime']),maglim=float(x['maglimit']),seeing=float(x['seeing']))
        if d%20==5: print(d,len(L),flush=True)
z=sorted(out.values(),key=lambda r:r['mjd']); json.dump(z,open('ztf_list.json','w')); print(len(z),'bad',bad)
for r in z: print(round(r['mjd'],4),round(r['day'],1),r['filt'],round(r['maglim'],2),round(r['seeing'],1),r['image'][4:45])
