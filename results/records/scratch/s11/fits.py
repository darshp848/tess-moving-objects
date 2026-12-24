from env import *
import inspect
from search import joint, followup as f
from astropy.time import Time
from astropy.coordinates import EarthLocation; import astropy.units as u
# ground positions: mjd mid, ra, dec, sigma arcsec, site
G=json.load(open(SC/sys.argv[1])); out=sys.argv[2]; steps=int(sys.argv[3]) if len(sys.argv)>3 else 900; SOFT=.04
def obs(m,s):
    t=Time(m,format='mjd',scale='utc'); jd=t.tdb.jd; q=f.SITE[s]; return jd,(known.eph()[0,3].compute(jd)+known.eph()[3,399].compute(jd))/known.AU+EarthLocation.from_geodetic(q[0]*u.deg,q[1]*u.deg,q[2]*u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au)
f.SITE['vst']=(-70.4042,-24.6157,2635)
OB=[obs(g['mjd'],g['site']) for g in G]
def resid(fr,p):
    q=orbit.pack(fr,p,np.zeros(len(p))); O=orbit.Orbits(q['bary'],q['jd'],min([j for j,_ in OB]+[q['jd'].min()])-20,max([j for j,_ in OB]+[q['jd'].max()])+20,h=8.); r=[]
    for g,(jd,ob) in zip(G,OB): e,n=f.offsets(O.seen(jd,ob)[0],g['ra'],g['dec']); r.append(np.stack([e/g['sig'],n/g['sig']],-1))
    return np.stack(r,1)
joint.G_resid=lambda p:(resid(S0['frame'],p)**2).sum((1,2)); joint.SOFT=SOFT
src=inspect.getsource(joint.posterior).replace("(V * V).sum(1) < ve**2","(V * V).sum(1) < 1.6*ve**2").replace("def posterior","def post3").replace("(np.maximum(z[ok], 0)**2 / 2).sum(1)","SOFT*(np.maximum(z[ok], 0)**2 / 2).sum(1) - G_resid(p[ok])/2"); exec(src,joint.__dict__)
D7=SC/'s0037_1_2'; F1,F2=stack.Field(D,'fast'),stack.Field(D7,'fast'); h1,S0=pickle.load(open(SC/'orbit_h.pkl','rb')); h2=json.load(open(SC/'hit37.json'))
# starts near the ground positions
r=np.concatenate([(resid(S0['frame'],S0['chain'][a:a+20000])**2).sum((1,2)) for a in range(0,len(S0['chain']),20000)]); k=np.argsort(r)[:3000]; print('best start chi2',r[k[0]].round(1),r[k[-1]].round(1)); S1=dict(S0); S1['chain']=S0['chain'][k]
S=joint.post3([F1,F2],[h1,h2],S1,walkers=64,steps=steps,n=1500,log=lambda *a,**k:None); S.update(sector=11,cam=1,ccd=4); pickle.dump((h1,S),open(SC/out,'wb')); s=S['summary']; print(json.dumps({k:s[k] for k in ('a','e','i','q','node','peri','r','z_best','z_median')}))
R=resid(S['frame'],S['chain'][-3000:]); j=(R**2).sum((1,2)).argmin(); m=np.median(R,0)
for g,a,b in zip(G,m,R[j]): print(g['name'],'model minus measured, arcsec',np.round(a*g['sig'],2),'best',np.round(b*g['sig'],2))
print('median chi2',np.median((R**2).sum((1,2))).round(2),'lowest',(R**2).sum((1,2)).min().round(2))
