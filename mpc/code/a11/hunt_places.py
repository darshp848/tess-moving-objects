import sys,json,numpy as np,time; sys.path[:0]=['/home/user/tess-moving-objects/mpc/code/a11','/home/user/tess-moving-objects/mpc/code']; import orb,fetch as f
from concurrent.futures import ThreadPoolExecutor as T
k=np.load(orb.S+'a11/track.npy'); t,ra,de=k[:,0],k[:,1],k[:,2]
# observable days only (Sun elongation via season Jul-Feb), steps of at most .1 deg
from astropy.time import Time
mon=np.array([d.month for d in Time(t,format='mjd').to_datetime()]); P=[]; last=None
for i in np.where((mon>=7)|(mon<=2))[0]:
    if last is None or np.hypot((ra[i]-ra[last])*np.cos(np.radians(de[i])),de[i]-de[last])>.10: P.append(i); last=i
print(len(P),'places',flush=True); s=time.time(); H={}
def one(i):
    if time.time()-s>float(sys.argv[1]): return None
    f.SEM=f.SEM
    try: L=f.list_exposures(round(float(ra[i]),3),round(float(de[i]),3),('ls-dr11',))
    except Exception as e: return ('x',i)
    for e in L:
        d=abs(e['mjd']-t[i]); 
        if d<14: H[e['name']]=dict(e,place_day=float(t[i])); 
    return ('n',i,len(L))
f_get=f.get; f.get=lambda u,p=None,to=150,n=4,post=None:f_get(u,p,25,1,post)
with T(4) as x: R=list(x.map(one,P))
print('answered',sum(r is not None and r[0]=='n' and True for r in R),'empty',sum(r is not None and r[0]=='n' and r[2]==0 for r in R),'skipped',sum(r is None for r in R),time.time()-s); json.dump(H,open('hunt.json','w'),indent=0); print(len(H)); [print(e['name'],e['filt'],e['ccd'],e['lay'],e['exptime'],e['x'],e['y'],e['mjd']-e['place_day']) for e in sorted(H.values(),key=lambda e:e['mjd'])]
