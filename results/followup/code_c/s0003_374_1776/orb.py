"""Orbit cloud from the S3 track and from ground positions. Ground (topocentric) predictions."""
import sys,json,numpy as np
sys.path[:0]=['/home/user/work/lead','/home/user/tess-moving-objects/tools/c']
import link,ephem
from from_peak import Small,convert
from jplephem.spk import SPK
from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as U
from astropy.utils import iers; iers.conf.auto_download=False; iers.conf.auto_max_age=None
W='/home/user/work/fu_slow/'; AU=ephem.AU; K=SPK.open('/home/user/work/de440s.bsp')
TG=np.arange(2453000.5,2461700.5,1.); PG=np.stack([K[0,i].compute(TG).T for i in (10,5,6,7,8)],1)/AU
SITE=dict(cfht=(-155.4689,19.8253,4204),decam=(-70.8065,-30.1690,2207),hsc=(-155.4761,19.8255,4139),ps1=(-156.2569,20.7082,3055),ztf=(-116.863,33.356,1712))
def geo(jd): return (K[0,3].compute(jd)+K[3,399].compute(jd))[:3]/AU
def obs(mjd,site):
    t=Time(mjd,format='mjd',scale='utc'); jd=t.tdb.jd; l=SITE[site]
    return jd,geo(jd)+EarthLocation.from_geodetic(l[0]*U.deg,l[1]*U.deg,l[2]*U.m).get_gcrs_posvel(t)[0].xyz.to_value(U.au)
F=Small('/home/user/work/lead/data/small/s0003_1_3','slow')
r_=json.load(open('/home/user/tess-moving-objects/results/part-c/s0003_1_3_slow.json')); pk=min(r_['peaks']['fwd'],key=lambda h:np.hypot(h['x']-373.7,h['y']-1776.3))
trk=convert(F,pk); D=link.Data([trk]); T0=D.t0
def sky(p,eps):
    """p (n,6) states; eps list of (jd tdb, observer xyz). Returns (len(eps),2,n) degrees."""
    j=np.array([e[0] for e in eps],float); o=np.array([e[1] for e in eps]); s=np.argsort(j); out=np.empty((len(j),2,len(p)))
    for i,q in enumerate(p):
        u=link.model(np.asarray(q,float),D.F,D.o0,T0,j[s],o[s],TG[0],PG,link.MASS)
        out[s,0,i]=np.degrees(np.arctan2(u[:,1],u[:,0]))%360; out[s,1,i]=np.degrees(np.arcsin(u[:,2]))
    return out
def cloud(n,seed=0,emax=1.):
    rng=np.random.default_rng(seed); L=trk['line']; tt=D.t; A=np.stack([np.ones(len(tt)),tt-T0],1); out=[]
    while len(out)<n:
        g=1/np.exp(rng.uniform(np.log(5),np.log(100))); p=np.array([0,0,0,0,g,rng.uniform(-1,1)*np.sqrt(2*link.GM*g)*g])
        e=rng.normal(0,L['sigma_pos'],2)/link.AS+(tt-tt.mean())[:,None]*rng.normal(0,L['sigma_rate'],2)/link.AS
        for _ in range(3):
            k=np.linalg.lstsq(A,D.Y+e-D.pred(p),rcond=None)[0]; p[:2]+=k[0]; p[2:4]+=k[1]
        if link.elements(D,p)['e']<emax: out.append(p)
    return np.array(out)
def els(p): return {k:np.array([link.elements(D,q)[k] for q in p]) for k in ('r','a','e','q','i')}
if __name__=='__main__':
    print(trk); C=cloud(4000); np.save(W+'cloud.npy',C); e=els(C)
    for k,v in e.items(): print(k,np.percentile(v,[2.5,16,50,84,97.5]).round(2))
    for c in ('',): print('retro',(e['i']>90).mean(),'e<.4',(e['e']<.4).mean())
    for y,m in ((2013,56600),(2014,57000),(2016,57650),(2017,58050),(2018,58330),(2018,58365),(2018,58380),(2018,58395),(2018,58410),(2018,58430),(2018,58450),(2019,58500),(2019,58750),(2020,59150),(2021,59500)):
        s=sky(C[:1500],[obs(m,'decam')])[0]; ok=np.ones(1500,bool); q=e['e'][:1500]<.4
        for l,w in (('all',ok),('e<.4',q)):
            a,b=s[0][w],s[1][w]; print(m,Time(m,format='mjd').iso[:10],l,'RA %.4f Dec %.4f'%(np.median(a),np.median(b)),'half-width 95%% E %.1f N %.1f arcsec'%((np.diff(np.percentile(a,[2.5,97.5]))[0]*1800*np.cos(np.radians(b.mean()))),np.diff(np.percentile(b,[2.5,97.5]))[0]*1800))
