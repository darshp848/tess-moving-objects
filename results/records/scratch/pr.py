S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
import sys,json,pickle,numpy as np; sys.path[:0]=['/home/user/tess-moving-objects',S+'tools/b']
from search import orbit,known; import archives as A; from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as U
h,P=pickle.load(open(S+'j3.pkl','rb')); r=np.random.default_rng(0); ch=P['chain']; k=r.choice(len(ch),40000,replace=False); q=orbit.pack(P['frame'],ch[k],P['chain_z'][k]); T0=2457000+P['t0']; mk=EarthLocation.from_geodetic(-155.4689*U.deg,19.8253*U.deg,4204*U.m); ct=EarthLocation.from_geodetic(-70.8065*U.deg,-30.1690*U.deg,2207*U.m)
O=orbit.Orbits(q['bary'],q['jd'],T0-10,T0+450,h=4.)
def pos(mj,loc,O=O):
    t=Time(mj,format='mjd',scale='utc'); jd=t.tdb.jd; ob=known.eph()[0,3].compute(jd)/known.AU+known.eph()[3,399].compute(jd)/known.AU+loc.get_gcrs_posvel(t)[0].xyz.to_value(U.au); return known.unit2sky(O.seen(jd,ob)[0])
N=json.load(open(S+'cf2.json')); chi=0
for d in ('80','102'): L=N[d]['L'][0]; ra,de=pos(N[d]['mjd'],mk); chi=chi+((ra-L['ra'])*np.cos(np.radians(de))*3600/.3)**2+((de-L['dec'])*3600/.3)**2
w=np.exp(-chi/2); print('chi2 of 4 numbers at 0.3 arcsec: best',chi.min().round(2),'n_eff',(w.sum()**2/(w**2).sum()).round(1),'orbits chi2<9:',(chi<9).sum()); sel=chi<12
R=[x for x in json.load(open(S+'j3_ssois.json')) if x['archive']=='decam' and 300<x['day']<450]; out=[]
for x in R:
    ra,de=pos(x['mjd']+x['exptime']/2/86400,ct); x['ra'],x['dec']=float(np.sum(w*ra)/w.sum()),float(np.sum(w*de)/w.sum()); c=np.cos(np.radians(x['dec'])); s=[np.sqrt((w*(ra-x['ra'])**2).sum()/w.sum())*c*3600,np.sqrt((w*(de-x['dec'])**2).sum()/w.sum())*3600]; x['sel']=[ra[sel].tolist(),de[sel].tolist()]; x['all']=[float(np.median(ra)),float(np.median(de))]
    print(x['image'],round(x['day'],2),x['filt'],x['exptime'],'conditioned on CFHT',round(x['ra'],5),round(x['dec'],5),'sd arcsec',np.round(s,1),'all-orbit median offset arcsec',round((x['all'][0]-x['ra'])*c*3600,1),round((x['all'][1]-x['dec'])*3600,1)); out.append(x)
json.dump(out,open(S+'dec3.json','w'))
