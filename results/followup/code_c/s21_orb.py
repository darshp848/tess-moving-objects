"""Orbit cloud of the S21 1-1 peak (1333.9, 1213.3) and places seen from the ground (topocentric, light time).
Adapted from the S3 slow follow-up. States are the six numbers of tools/c/link.py at its own epoch."""
import sys,os,json,numpy as np
sys.dont_write_bytecode=True
sys.path[:0]=['/home/user/work/lead','/home/user/tess-moving-objects/tools/c','/home/user/work/fu_s21/lead']
import link,ephem; from search import geom   # taken from the field copy, whatever the current folder is
from from_peak import Small,convert
from jplephem.spk import SPK
from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as U
from astropy.utils import iers; iers.conf.auto_download=False; iers.conf.auto_max_age=None
W='/home/user/work/fu_s21/'; AU=ephem.AU; K=SPK.open('/home/user/work/de440s.bsp')
TG=np.arange(2453000.5,2461900.5,1.); PG=np.stack([K[0,i].compute(TG).T for i in (10,5,6,7,8)],1)/AU
SITE=dict(kpno=(-111.6,31.963,2120),cfht=(-155.4689,19.8253,4204),decam=(-70.8065,-30.1690,2207),hsc=(-155.4761,19.8255,4139),ps1=(-156.2569,20.7082,3055),ztf=(-116.863,33.356,1712))
def geo(jd): return (K[0,3].compute(jd)+K[3,399].compute(jd))[:3]/AU
def obs(mjd,site):
    t=Time(mjd,format='mjd',scale='utc'); jd=t.tdb.jd
    if site=='geo': return jd,geo(jd)
    l=SITE[site]
    return jd,geo(jd)+EarthLocation.from_geodetic(l[0]*U.deg,l[1]*U.deg,l[2]*U.m).get_gcrs_posvel(t)[0].xyz.to_value(U.au)
# S21_PEAK="x,y,mode" selects another peak of the same field (known-object controls)
_x,_y,_m=os.environ.get('S21_PEAK','1333.9,1213.3,slow').split(',')
F=Small('/home/user/work/lead/data/small/s0021_1_1',_m)
r_=json.load(open('/home/user/tess-moving-objects/results/part-c/s0021_1_1%s.json'%('' if _m=='fast' else '_slow'))); pk=min(r_['peaks']['fwd'],key=lambda h:np.hypot(h['x']-float(_x),h['y']-float(_y)))
trk=convert(F,pk); D=link.Data([trk]); T0=D.t0
def sky(p,eps):
    """p (n,6) states; eps list of (jd tdb, observer xyz). Returns (len(eps),2,n) degrees."""
    j=np.array([e[0] for e in eps],float); o=np.array([e[1] for e in eps]); s=np.argsort(j); out=np.empty((len(j),2,len(p)))
    for i,q in enumerate(p):
        u=link.model(np.asarray(q,float),D.F,D.o0,T0,j[s],o[s],TG[0],PG,link.MASS)
        out[s,0,i]=np.degrees(np.arctan2(u[:,1],u[:,0]))%360; out[s,1,i]=np.degrees(np.arcsin(u[:,2]))
    return out
def cloud(n,seed=0,emax=1.,rlim=(5,60),shift=(0,0,0,0)):
    """Bound orbits that match the track with random errors; shift moves the track (arcsec, arcsec/day) for controls."""
    rng=np.random.default_rng(seed); L=trk['line']; tt=D.t; A=np.stack([np.ones(len(tt)),tt-T0],1); out=[]; tr=0; sh=np.array(shift[:2])/link.AS+(tt-tt.mean())[:,None]*np.array(shift[2:])/link.AS
    while len(out)<n:
        tr+=1; g=1/np.exp(rng.uniform(*np.log(rlim))); p=np.array([0,0,0,0,g,rng.uniform(-1,1)*np.sqrt(2*link.GM*g)*g])
        e=sh+rng.normal(0,L['sigma_pos'],2)/link.AS+(tt-tt.mean())[:,None]*rng.normal(0,L['sigma_rate'],2)/link.AS
        for _ in range(3):
            k=np.linalg.lstsq(A,D.Y+e-D.pred(p),rcond=None)[0]; p[:2]+=k[0]; p[2:4]+=k[1]
        if 1/70<p[4] and link.elements(D,p)['e']<emax: out.append(p)
        if tr>200*n: break
    return np.array(out)
def els(p): return {k:np.array([link.elements(D,q)[k] for q in p]) for k in ('r','rho','a','e','q','i')}
def state(p):
    """Barycentric ICRF state (au, au/day) at T0 (JD TDB, the object's own time as link.py defines it)."""
    rho=1/p[4]; u=p[0]*D.F[0]+p[1]*D.F[1]+D.F[2]; return np.r_[D.o0+rho*u,rho*(p[2]*D.F[0]+p[3]*D.F[1])+rho*p[5]*u]
if __name__=='__main__':
    print(trk); C=cloud(4000); np.save(W+'cloud.npy',C); e=els(C)
    for k,v in e.items(): print(k,np.percentile(v,[.5,2.5,16,50,84,97.5,99.5]).round(2))
    print('retro',(e['i']>90).mean(),'e<.4',(e['e']<.4).mean(),'T0',T0)
    for m in (57450,57800,58150,58500,58750,58800,58840,58868,58882,58896,58920,58950,58990,59150,59250,59600,59950,60700):
        s=sky(C[:1000],[obs(m,'decam')])[0]; q=e['e'][:1000]<.4
        for l,w in (('all',q|True),('e<.4',q)):
            a,b=s[0][w],s[1][w]; print(m,Time(m,format='mjd').iso[:10],l,'RA %.4f Dec %.4f'%(np.median(a),np.median(b)),'half-width 95%% E %.1f N %.1f arcsec'%((np.diff(np.percentile(a,[2.5,97.5]))[0]*1800*np.cos(np.radians(b.mean()))),np.diff(np.percentile(b,[2.5,97.5]))[0]*1800))
