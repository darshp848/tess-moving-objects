"""Exposures of the Legacy viewer at the orbit place on every date the viewer shows near the path (looks for exposures nobody measured)."""
import json,sys,re,numpy as np; sys.path[:0]=['/home/user/tess-moving-objects/mpc/code','/home/user/tess-moving-objects/mpc/code/a5']; import fetch as f,orbit5 as o,glob
from concurrent.futures import ThreadPoolExecutor as T
st=np.array(json.load(open(f.D+'../../wt/archive-hunt/results/archive/a5_orbit_decam.json'))['state'])
def place(m): jd,OB=o.setup(np.array(m)); return o.pred(st,jd,OB)
known=sorted({round(e['mjd'],1) for p in glob.glob(f.D+'list_11[3-7].*_[2-6]*.json') for e in json.load(open(p))})
g=sorted(set(known)|set(np.arange(57000,60400,60.)))
P=place(g)
def one(a):
    m,p=a
    try: L=f.list_exposures(round(p[0],3),round(p[1],3))
    except Exception as e: return []
    return [(e,) for e in L]
with T(4) as x: R=[e for l in x.map(one,zip(g,P)) for (e,) in l]
U={e['name']:e for e in R}; N=sorted(U.values(),key=lambda e:e['mjd']); Q=place([e['mjd'] for e in N]); out=[]
for e,p in zip(N,Q):
    try: L=f.list_exposures(round(p[0],3),round(p[1],3))
    except Exception as x: print(e['name'],'no list'); continue
    z=[k for k in L if k['name']==e['name']]
    if z: print('ON',z[0]['name'],z[0]['filt'],z[0]['exptime'],z[0]['id'],z[0]['x'],z[0]['y'],z[0]['lay'],'%.6f %.6f'%tuple(p[:2]),flush=True); out.append(dict(z[0],ra=p[0],dec=p[1]))
json.dump(out,open(f.D+'../../a5/extra.json','w'),indent=1); print('done',len(N))
