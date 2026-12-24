"""Legacy viewer: every DECam exposure taken while part of the orbit cloud was on it, for regions up to MAXLEN arcmin. Places only, no pixels."""
import sys,json,pickle,numpy as np
sys.path[:0]=['/home/user/fu','/home/user/fu/tools/b']
from search import followup as f; from astropy.time import Time
D='/home/user/data/fu/s0007_1_3_slow_1666_1976/'; h,S=pickle.load(open(D+'orbit.pkl','rb')); C=f.Cloud(S,1500,-420,420); m0=C.T0-2400000.5; seen={}; out={}
for d in np.arange(-400,401,8.):
    U=C.at(m0+d); m=np.median(U,1); ra0,de0=[float(v) for v in f.known.unit2sky(m/np.linalg.norm(m))]; E,N=f.offsets(U,ra0,de0); L=f.orbit.region(U)[0]*60; n=max(1,int(L/12)); order=np.argsort(E)
    for g in np.array_split(order,n):
        ra,de=ra0+np.median(E[g])/3600/np.cos(np.radians(de0)),de0+np.median(N[g])/3600; k=(round(ra*8),round(de*8))
        if k not in seen:
            try: seen[k]=f.legacy_at(k[0]/8,k[1]/8)
            except Exception as e: seen[k]=[]; print('no answer',k,str(e)[:60])
        for ccd,ref in seen[k]:
            t=Time(f'20{ref[4:6]}-{ref[6:8]}-{ref[8:10]}T{ref[11:13]}:{ref[13:15]}:{ref[15:17]}').mjd
            if abs(t-m0-d)<=5: out.setdefault(ref,dict(day=t-m0,L=round(L,1),ccds={}))['ccds'][ccd]=1
for k,v in sorted(out.items()): print(k,round(v['day'],2),'region',v['L'],list(v['ccds']))
dates=sorted({r[4:10] for q in seen.values() for _,r in q}); print('places asked',len(seen),'nights in the area',dates)
json.dump({k:dict(v,ccds=list(v['ccds'])) for k,v in out.items()},open(D+'legscan.json','w'))
