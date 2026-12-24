# all MPCORB + JPL comet + supplement orbits: elements close to the cloud, and position in Sept 2018 (two-body rough, any along-orbit place)
from orb import *; import gzip
f=np.load('post0.npy'); E_=el(f); lim={k:np.percentile(E_[k],[.5,99.5]) for k in E_}; print({k:v.round(2) for k,v in lim.items()})
raw=gzip.open(known.CACHE/'MPCORB.DAT.gz','rt',errors='replace').read().split('\n'); i0=[i for i,l in enumerate(raw) if l.startswith('-----')][0]+1; n=0
def num(s): 
    try: return float(s)
    except: return np.nan
R=[]
for l in raw[i0:]:
    if len(l)<160: continue
    a=num(l[92:103])
    if not a>5.4: continue
    R.append((l[166:194].strip() or l[:7],num(l[8:13]),a,num(l[70:79]),num(l[59:68]),num(l[48:57]),num(l[37:46]),num(l[26:35]),l[20:25],l[105:106],l[127:136]))
print('orbits a>5.4:',len(R))
c=json.load(open(known.CACHE/'comets.json')); print(type(c),list(c)[:5] if isinstance(c,dict) else c[0]); F=c.get('fields'); print(F)
if F:
    for r in c['data']:
        d=dict(zip(F,r)); 
        q,e=num(d.get('q')),num(d.get('e')); R.append((d.get('full_name') or d.get('pdes'),num(d.get('M1')),q/(1-e) if e<1 else 1e6,e,num(d.get('i')),num(d.get('om') or d.get('node')),num(d.get('w') or d.get('peri')),np.nan,str(d.get('epoch')),'C',''))
s=json.load(open(W+'../sd/supp.json')); print(type(s),len(s),(s[0] if isinstance(s,list) else list(s.items())[0]))
# orbit plane test: distance of the object direction (heliocentric) from the orbit plane, and pole difference
X,V=helio(np.median(f,0)[None]); X=X[0];V=V[0]; ce,se=np.cos(known.EPS),np.sin(known.EPS); M=np.array([[1,0,0],[0,ce,se],[0,-se,ce]]); h=np.cross(M@X,M@V); h/=np.linalg.norm(h)
O=[]
for r in R:
    i,nd=np.radians(r[4]),np.radians(r[5]); p=np.array([np.sin(i)*np.sin(nd),-np.sin(i)*np.cos(nd),np.cos(i)]); O.append(np.degrees(np.arccos(np.clip(p@h,-1,1))))
O=np.array(O); 
for j in np.argsort(O)[:40]: print(round(O[j],2),R[j])
