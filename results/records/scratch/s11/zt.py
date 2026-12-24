import sys; from env import *
from search import followup as f
import requests,csv,io,time
from concurrent.futures import ThreadPoolExecutor
h,S=pickle.load(open(SC/'orbit_g3.pkl','rb')); C=f.Cloud(S,400,500,1950,h=4.); mj0=C.T0-2400000.5; p=SC/'zl.json'
if not p.exists():
    pos=[]
    for d in np.arange(59222-mj0,59450-mj0,10.):
        ra,de,_,_=C.middle(mj0+d,'ztf'); pos.append((d,ra,de))
    def one(a):
        for k in range(8):
            try:
                r=requests.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci',params=dict(POS=f'{a[1]:.5f},{a[2]:.5f}',ct='csv'),timeout=(10,60))
                if r.ok and 'obsjd' in r.text: return a[0],[x for x in csv.DictReader(io.StringIO(r.text)) if abs(float(x['obsjd'])-2400000.5-mj0-a[0])<=5.01 and int(x['infobits'])<33554432]
            except requests.RequestException: pass
            time.sleep(2+k)
        return a[0],None
    out={}; bad=[]
    with ThreadPoolExecutor(4) as ex:
        for d,L in ex.map(one,pos):
            print(d,None if L is None else len(L),flush=True)
            if L is None: bad.append(d); continue
            for x in L: j=float(x['obsjd'])-2400000.5; im=f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_o_q{x['qid']}_sciimg.fits"; out[im]=dict(image=im,mjd=j,day=j-mj0,filt=x['filtercode'],exptime=float(x['exptime']),maglim=float(x['maglimit']))
    print('list',len(out),'no answer',bad,flush=True); json.dump(sorted(out.values(),key=lambda r:r['mjd']),open(p,'w'))
Z=json.load(open(p))
for nm,a,b in (('2021',59215,59460),('2022',59560,59830),('2023',59930,60190),('2024',60290,60560)):
    L=[r for r in Z if a<r['mjd']<b]; print(nm,'images',len(L),'median limit',np.median([r['maglim'] for r in L]).round(2) if L else '',flush=True)
    if len(L)<5: continue
    D_=f.Cloud(S,3000,a-mj0-20,b-mj0+20,seed=3,h=4.); print(nm,json.dumps(f.ztf_stack(D_,L,REG=5,INN=80,inject=(21.6,22.0,22.4),nmax=90)),flush=True)
