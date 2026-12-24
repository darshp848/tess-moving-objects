import sys,json,numpy as np;sys.path.insert(0,'/home/user/tess-moving-objects')
from methods import forced
import search
from search import known
from concurrent.futures import ThreadPoolExecutor
P=forced.pair(json.load(open('/tmp/p2tracks.json')));print(P['verdict'],{k:P['fit'][k] for k in('a','e','i','r','q')})
import link,ephem
D=P['D'];sd=known.sector_days();mids=known.mids()
for s in (18,20,42,43,44,45,46,47,57,58,59,60,70,71,72,73,74,85,86,87,97,98,99,100):
  if s not in mids: continue
  t=mids[s]-2457000.;ob=ephem.tess(np.array([t+2457000.]));S=[]
  for p in P['orbits'][:60]:
    u=link.model(p,D.F,D.o0,D.t0,np.array([t+2457000.]),ob,link.PT[0],link.PP,link.MASS)[0];S.append((np.degrees(np.arctan2(u[1],u[0]))%360,np.degrees(np.arcsin(u[2]))))
  S=np.array(S);ra,de=np.median(S,0);sp=np.ptp(S,0)*[np.cos(np.radians(de)),1]*171
  def chk(c):
    try:
      w=known.wcs_of(known.field(s,*c));x,y=known.sky2pix(w,S[:,0],S[:,1]);on=(x>0)&(x<2047)&(y>0)&(y<2047);return c,on.mean(),np.nanmedian(x),np.nanmedian(y)
    except Exception as e: return c,0,0,0
  with ThreadPoolExecutor(4) as ex: r=[q for q in ex.map(chk,[(c,k) for c in(1,2,3,4) for k in(1,2,3,4)]) if q[1]>0]
  print(s,ra.round(3),de.round(3),'spread px',sp.round(1),r,flush=True)
