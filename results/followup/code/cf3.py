S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
import sys,json,pickle,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,known; from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as U
h,P=pickle.load(open(S+'j3.pkl','rb')); r=np.random.default_rng(0); ch=P['chain']; k=r.choice(len(ch),min(20000,len(ch)),replace=False); q=orbit.pack(P['frame'],ch[k],P['chain_z'][k]); T0=2457000+P['t0']; O=orbit.Orbits(q['bary'],q['jd'],T0-10,T0+130,h=2.); loc=EarthLocation.from_geodetic(-155.4689*U.deg,19.8253*U.deg,4204*U.m)
N=json.load(open(S+'cf2.json')); E=[];Nn=[];SN=[];PH=[];FL=[];days=[]
from scipy.ndimage import maximum_filter
for d,v in N.items():
    t=Time(v['mjd'],format='mjd',scale='utc'); jd=t.tdb.jd; ob=known.eph()[0,3].compute(jd)/known.AU+known.eph()[3,399].compute(jd)/known.AU+loc.get_gcrs_posvel(t)[0].xyz.to_value(U.au); ra,de=known.unit2sky(O.seen(jd,ob)[0]); E.append((ra-v['ra0'])*np.cos(np.radians(v['de0']))*3600/.2); Nn.append((de-v['de0'])*3600/.2); z=np.load(S+f'cf_{d}.npz'); SN.append(z['sn']); PH.append(np.median(z['phi'][z['phi']>0])); FL.append(z['fl']); days.append(d)
E,Nn=np.array(E),np.array(Nn); PH=np.array(PH); W=np.sqrt(PH); W/=np.sqrt((W**2).sum()); HW=SN[0].shape[0]//2; SM=[maximum_filter(s,3) for s in SN]; print('weights',dict(zip(days,W.round(2))))
def tot(dx,dy,M): 
    y=np.rint(Nn+dy+HW).astype(int); x=np.rint(E+dx+HW).astype(int); return np.array([M[i][np.clip(y[i],0,2*HW),np.clip(x[i],0,2*HW)] for i in range(len(M))])
def best(dx,dy): a=tot(dx,dy,SM); s=(a*W[:,None]).sum(0); j=s.argmax(); return s[j],j,a[:,j]
s0,j,a=best(0,0); print('ON best',s0.round(2),'per night',dict(zip(days,a.round(1))),'place E,N arcsec per night',[(round(float(E[i,j]*.2),1),round(float(Nn[i,j]*.2),1)) for i in range(len(days))])
print('orbit',{c:float(v[j].round(3)) for c,v in q['el'].items()},'dist',q['delta'][j])
off=[]
while len(off)<200:
    dx,dy=r.uniform(-350,350),r.uniform(-350,350)
    if np.hypot(dx,dy)>100: off.append(best(dx,dy)[0])
off=np.array(off); print('OFF 200: median',np.median(off).round(2),'95%',np.percentile(off,95).round(2),'max',off.max().round(2),'p',(1+(off>=s0).sum())/201)
for (d,v) in N.items():
    for L in v['L']: print('peak',d,L['sn'],L['dx'],L['dy'],'orbits within 1 arcsec there; their S/N on other nights:')
for d0,i0 in (('80',days.index('80')),('102',days.index('102'))):
    L=N[d0]['L'][0]; m=np.hypot(E[i0]*.2-L['dx'],Nn[i0]*.2-L['dy'])<1.; b=tot(0,0,SM)[:,m]; print(d0,'n orbits',m.sum(),'best others',(b.max(1)).round(1), 'best total',(b*W[:,None]).sum(0).max().round(2)if m.any() else None)
