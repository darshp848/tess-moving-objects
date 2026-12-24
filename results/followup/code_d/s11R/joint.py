"""One orbit for the TESS numbers and any set of ground positions; covariance; prediction of positions not used. joint.py NAME[,NAME..] [--predict NAME,..]"""
import sys,pickle,json; sys.path[:0]=['/home/user/tess-moving-objects']
import numpy as np
from search import followup as f, known, orbit
from astropy.time import Time; import astropy.units as u; from astropy.coordinates import EarthLocation
from scipy.stats import chi2 as c2d
D='/home/user/data/fu/s0011_1_2_fast_224_1538/'; h,S=pickle.load(open(D+'orbit.pkl','rb')); T0=2457000+S['t0']; m0=T0-2400000.5
SITE={}
for l in open(known.cached('ObsCodes.html',''),encoding='latin1'):
    try: SITE[l[:3]]=(float(l[4:13]),float(l[13:21]),float(l[21:30]))
    except ValueError: pass
def observer(mjd,code):
    t=Time(mjd,format='mjd',scale='utc'); jd=t.tdb.jd; o=(known.eph()[0,3].compute(jd)+known.eph()[3,399].compute(jd))/known.AU; lo,rc,rs=SITE[code]; a=6378137.; g=EarthLocation.from_geocentric(rc*np.cos(np.radians(lo))*a*u.m,rc*np.sin(np.radians(lo))*a*u.m,rs*a*u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au); return jd,o+g
ch=S['chain']; l0,g0,sl,sg=ch[:,4].mean(),ch[:,5].mean(),ch[:,4].std(),ch[:,5].std()
B_=lambda p:np.c_[np.ones(len(p)),(u_:=(p[:,4]-l0)/sl),(v_:=(p[:,5]-g0)/sg),u_*u_,u_*v_,v_*v_,u_**3,u_*u_*v_,u_*v_*v_,v_**3]
K=np.linalg.lstsq(B_(ch),ch[:,:4],rcond=None)[0]; Li=np.linalg.inv(np.linalg.cholesky(np.cov((ch[:,:4]-B_(ch)@K).T))); TW=lambda p:Li@(p[:,:4]-B_(p)@K).T
def orbits(p,ts):
    q=orbit.pack(S['frame'],p,np.zeros(len(p))); lo,hi=min([T0]+[t+2400000.5 for t in ts])-30,max([T0]+[t+2400000.5 for t in ts])+30; return orbit.Orbits(q['bary'],q['jd'],lo,hi,h=4.),q
def resid(p,obs,OB=None):
    """obs: list of (mjd, code, ra, dec, err). Returns E,N residuals (model minus observed, arcsec) and elements."""
    O,q=orbits(p,[o[0] for o in obs]); R=[]
    for k,o in enumerate(obs): U=O.seen(*(OB[k] if OB else observer(o[0],o[1])))[0]; e,n=f.offsets(U,o[2],o[3]); R+=[e/o[4],n/o[4]]
    return np.array(R),q
def fit(obs,start,it=15,tess=True):
    OB=[observer(o[0],o[1]) for o in obs]; st=np.r_[ch[:,:4].std(0),.02,3e-5]*.05; p=start.copy(); best=None; bad=0; lam=0
    for _ in range(it):
        B=np.repeat(p[None],7,0)
        for j in range(6): B[j+1,j]+=st[j]
        r,q=resid(B,obs,OB); R=np.vstack([r,TW(B)]) if tess else r; c2=float((R[:,0]**2).sum())
        J=(R[:,1:]-R[:,:1])/st
        if best is None or c2<best['chi2']-1e-4: best=dict(chi2=c2,p=p.copy(),cov=np.linalg.pinv((J*st).T@(J*st))*np.outer(st,st),el={a:float(v[0]) for a,v in q['el'].items()},res=r[:,0],tess=TW(B)[:,0],delta=float(q['delta'][0]),dof=len(R)-6); bad=0
        else: bad+=1
        if bad>3: break
        dx=np.linalg.lstsq(J*st,-R[:,0],rcond=1e-10)[0]; m=np.abs(dx[4:]*st[4:]/np.array([sl,sg])).max(); p=best['p']+0*p if bad>1 else p; p=p+dx*st*(1 if m<1 else 1/m)*(.5 if bad else 1)
    return best
def fitbest(obs,n=8,**k):
    """Several starts: the cloud members nearest to the first ground positions."""
    s=ch[np.random.default_rng(1).choice(len(ch),6000,replace=False)]; r,_=resid(s,obs[:1]+obs[-1:]); o=np.argsort((r**2).sum(0))[:n]; F=[fit(obs,s[i],**k) for i in o]; return min(F,key=lambda b:b['chi2'])
def tracks(names):
    T=pickle.load(open(D+'itf_tracks.pkl','rb')); out={}
    for k,v in T.items():
        if k[0] in names: out[k]=[(x[0],k[1],x[1],x[2],.3) for x in sorted(v)]
    return out
def predict(b,obs,n=400):
    """Offset observed minus predicted, sigma ellipse, chi2 of the mean place; speed difference."""
    P=np.random.default_rng(0).multivariate_normal(b['p'],b['cov'],n); P[0]=b['p']; r,_=resid(P,[(*o[:4],1.) for o in obs]); r=r.reshape(len(obs),2,-1); mean=r.mean(0); C=np.cov(mean)+np.eye(2)*.3**2/len(obs); d=-mean[:,0]; ev,ec=np.linalg.eigh(C); t=np.array([o[0] for o in obs]); w=(r-mean[None])*((t-t.mean())[:,None,None]); v=-(w.sum(0)/((t-t.mean())**2).sum())/24; return dict(offset=d.round(2).tolist(),sigma=np.sqrt(ev[::-1]).round(2).tolist(),chi2=round(float(d@np.linalg.inv(C)@d),2),speed_diff=v[:,0].round(2).tolist(),speed_err=round(.3/np.sqrt(((t-t.mean())**2).sum())/24,2))
if __name__=='__main__':
    nm=sys.argv[1].split(','); T=tracks(nm+(sys.argv[3].split(',') if len(sys.argv)>3 else [])); use=[o for k,v in sorted(T.items()) if k[0] in nm for o in v]
    for k,v in sorted(T.items()): print(k,[(round(o[0],5),round(o[2],5),round(o[3],5)) for o in v])
    b=fitbest(use); print('chi2',round(b['chi2'],2),'dof',b['dof'],'prob',round(float(c2d.sf(b['chi2'],b['dof'])),4),'tess part',round(float((b['tess']**2).sum()),2),'delta',round(b['delta'],4),{a:round(v,5) for a,v in b['el'].items()}); print('residuals E,N "',(b['res'].reshape(-1,2)*.3).round(2).tolist()); q=orbit.pack(S['frame'],np.random.default_rng(0).multivariate_normal(b['p'],b['cov'],2000),np.zeros(2000)); print('sigma',{a:round(float(v.std()),5) for a,v in q['el'].items()})
    for k,v in sorted(T.items()):
        if k[0] not in nm: print('PREDICTION',k,predict(b,v))
    pickle.dump(b,open(D+'joint_'+'_'.join(nm)+'.pkl','wb'))
    P=np.random.default_rng(0).multivariate_normal(b['p'],b['cov'],500); P[0]=b['p']; O,_=orbits(P,[58600.])
    for nme,t in (('r 27 Apr',58600.26727419),('z 27 Apr',58600.27373615),('g 7 Jun',58641.12435)): U=O.seen(*observer(t,'W84'))[0]; ra,de=known.unit2sky(U[:,0:1]); e,n=f.offsets(U,ra[0],de[0]); print(nme,'RA %.6f Dec %.6f'%(ra[0],de[0]),'sigma E,N "',e.std().round(2),n.std().round(2))
