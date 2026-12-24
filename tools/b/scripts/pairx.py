import sys,json,numpy as np; sys.path[:0]=['.','tools/c']
import link, ephem, from_peak; from search import geom, known
from scipy.optimize import brentq
class Pseudo:
    """Field geometry from the CCD header alone; time span solved from the path ends the search printed."""
    def __init__(s,sec,cam,ccd,tref,h):
        fd=known.field(sec,cam,ccd); s.w=known.wcs_of(fd); s.meta=dict(sector=sec,cam=cam,ccd=ccd); s.obs=geom.observer(np.arange(fd['t0']-1,fd['t1']+1,.25)); s.tref=tref
        def ends(L):
            t=np.array([tref-L/2,tref+L/2]); T=geom.Tile(s.w,h['tx']+128,h['ty']+128,t,s.obs,tref); return T.path(h['delta'],h['va'],h['vb'])+[h['x'],h['y']]
        L=np.arange(20,30,.02); e=[np.abs(ends(l)-np.array(h['ends'])).max() for l in L]; s.err=min(e); s.L=L[int(np.argmin(e))]; s.t=np.linspace(tref-s.L/2,tref+s.L/2,300)
def get(f,x,mode=''): 
    d=json.load(open(f)); return d,min((h for h in d['peaks']['fwd'] if h['good']),key=lambda h:abs(h['x']-x))
R='/home/user/tess-moving-objects/results/part-b/'; S=sys.argv[1]
d1,h1=get(S+'/M/s0001_1_2.json',89.7); d2,h2=get(R+'s0029_1_1.json',874.7)
F1=Pseudo(1,1,2,d1['tref'],h1); F2=Pseudo(29,1,1,d2['tref'],h2); print('span',F1.L,F1.err,F2.L,F2.err)
print('S1 peak',{k:h1[k] for k in('x','y','vx','vy','delta','z','seg','ends')}); 
for sp,sr in ((3.,.3),(8.,.8),(15.,1.5)):
    a=from_peak.convert(F1,h1); b=from_peak.convert(F2,h2,(sp,sr)); r=link.fit([a,b]); print('S29 errors',sp,'arcsec',sr,'arcsec/day ->',link.verdict(r),{k:round(float(v),3) for k,v in r.items() if np.isscalar(v) and not isinstance(v,(str,bool))})
print('keys',{k:(np.asarray(v).shape if not isinstance(v,(str,bool)) else v) for k,v in r.items()})
b=from_peak.convert(F2,h2); rng=np.random.default_rng(1); n=0; N=250
for k in range(N):
    px,py=rng.uniform(0,2048,2); T=geom.Tile(F1.w,h1['tx']+128,h1['ty']+128,F1.t,F1.obs,F1.tref); q=T.path(h1['delta'],h1['va'],h1['vb'])+[px,py]
    n+=link.verdict(link.fit([from_peak.convert(F1,dict(h1,x=px,y=py,ends=q[[0,-1]].tolist())),b]))=='LINK'
print('chance: the S1 peak at random places on its CCD links',n,'of',N)
