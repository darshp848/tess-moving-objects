from env import *
from search import followup as f
import archives as A, csv, io, re, requests
from astropy.time import Time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
h,S=pickle.load(open(SC/'orbit.pkl','rb')); lo,hi=float(sys.argv[1]),float(sys.argv[2]); C=f.Cloud(S,600,lo-10,hi+10); mj0=C.T0-2400000.5
# 8 orbits spread along the region
U=C.at(mj0+(hi if abs(hi)>abs(lo) else lo)); m=U.mean(1); a,d=f.offsets(U,*known.unit2sky(m/np.linalg.norm(m))); X=np.c_[a,d]; X=X-X.mean(0); l=X@np.linalg.svd(X,full_matrices=False)[2][0]; k=np.argsort(l)[np.linspace(10,589,8).astype(int)]
H=C.q['helio'][k]; J=C.q['jd'][k]; print('orbits',np.round(C.q['el']['r'][k],2),np.round(C.q['el']['a'][k],1))
def one(j):
    ce,se=np.cos(known.EPS),np.sin(known.EPS); R=np.array([[1,0,0],[0,ce,se],[0,-se,ce]]); import inspect
    r=R@H[j][:3]; v=R@H[j][3:]; e=np.cross(v,np.cross(r,v))/known.GMS-r/np.linalg.norm(r); ee=np.linalg.norm(e); a=1/(2/np.linalg.norm(r)-v@v/known.GMS); el=orbit.elements(H[j][None,:3],H[j][None,3:]); cosE=(1-np.linalg.norm(r)/a)/ee; E=np.arctan2((r@v)/np.sqrt(known.GMS*a)/ee,cosE); M=np.degrees(E-ee*np.sin(E))%360
    fm=lambda m:Time(m,format='mjd').to_datetime().strftime('%Y %m %d')
    p=dict(lang='en',search='orbel',epoch=f'{J[j]:.5f}',a=f'{a:.7f}',e=f'{ee:.7f}',i=f"{el['i'][0]:.6f}",longi=f"{el['node'][0]:.6f}",peri=f"{el['peri'][0]:.6f}",anom=f'{M:.6f}',epoch1=fm(mj0+lo),epoch2=fm(mj0+hi),eellipse='',eunits='arcseconds',extres='no',xyres='no',format='tsv')
    for t in range(5):
        try:
            s=requests.get(A.SSOIS,p,timeout=120).text
            if s.startswith('Image'): return list(csv.DictReader(io.StringIO(s),delimiter='\t'))
        except requests.RequestException: pass
        time.sleep(3+2*t)
    print('no answer',j,s[:100] if 's' in dir() else ''); return None
import time
with ThreadPoolExecutor(3) as p: R=list(p.map(one,range(8)))
rows={}
for j,L in enumerate(R):
    for x in L or []: rows.setdefault((x['Telescope/Instrument'],x['Image'].split()[0]),[x,[]])[1].append(j)
print(len(rows)); print(Counter(k[0] for k in rows))
O=[]
for (t,im),(x,js) in sorted(rows.items(),key=lambda q:float(q[1][0]['MJD'])):
    if t.startswith('TESS') or 'NEOSSat' in t: continue
    ra,de,L,W=C.middle(float(x['MJD'])); print(round(float(x['MJD']),4),round(float(x['MJD'])-mj0,1),t,im,x['Filter'],x['Exptime'],'orbits',js,'region',round(L,2),round(W,2)); O.append(dict(tel=t,image=im,mjd=float(x['MJD']),filt=x['Filter'],exp=x['Exptime'],orbits=js,url=x.get('Datalink') or x.get('MetaData')))
json.dump(O,open(SC/f'sso_{lo:.0f}_{hi:.0f}.json','w'))
