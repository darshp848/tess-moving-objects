"""Usage: xa26.py "2025 XA26". Orbits allowed by the published positions of an object, and where they put it in January 2019.
Then the same fit with the places of the TESS peak added."""
import sys,json,pickle,re,numpy as np
sys.path[:0]=['/home/user/fu']
from search import followup as f,known,orbit
from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as u
DES=sys.argv[1]; D='/home/user/data/fu/s0007_1_3_slow_1666_1976/'; f.SITE['rubin']=(-70.7494,-30.2446,2650)
def ground(mjd,site):
    t=Time(mjd,format='mjd',scale='utc'); jd=t.tdb.jd; s=f.SITE[site]; return jd,(known.eph()[0,3].compute(jd)+known.eph()[3,399].compute(jd))/known.AU+EarthLocation.from_geodetic(s[0]*u.deg,s[1]*u.deg,s[2]*u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au)
O80=json.load(open(D+''+DES.replace(' ','_')+'/obs.json'))[0]['OBS80'].splitlines(); obs=[]
for l in O80:
    m=Time(f'{l[15:19]}-{l[20:22]}-{l[23:25]}').mjd+float('0'+l[25:32]); ra=15*(int(l[32:34])+int(l[35:37])/60+float(l[38:44])/3600); de=(int(l[45:47])+int(l[48:50])/60+float(l[51:56])/3600)*(-1 if l[44]=='-' else 1); obs.append((*ground(m,{'X05':'rubin'}[l[77:80]]),ra,de,.2))
h,S=pickle.load(open(D+'orbit.pkl','rb')); b=S['best']; T7=2457000+S['t0']; ob7=known.tess(7); O7=orbit.Orbits(b['bary'],b['jd'],T7-40,T7+40); tess=[]
for dt in (-11,-4,4,11):
    jd=T7+dt; o=ob7(S['t0']+dt); o=np.asarray(o).ravel(); ra,de=known.unit2sky(O7.seen(jd,o)[0]); tess.append((jd,o,float(ra[0]),float(de[0]),4.))
print('TESS places',[(round(q[0]-2457000,1),round(q[2],4),round(q[3],4)) for q in tess])
k=len(obs)//2; jd0,R,ra0,de0,_=obs[k]; s,sv=[z[0] for z in known.sun_state(jd0)]; n=known.sky2unit(ra0,de0); e=np.cross([0,0,1.],n); e/=np.linalg.norm(e); q=np.cross(n,e); dR=(ground(jd0-2400000.5+.5,'rubin')[1]-ground(jd0-2400000.5-.5,'rubin')[1]); fr=dict(R0=R-s,V0=np.zeros(3)-sv*0+0.,n=n,e=e,q=q,t0=jd0-2457000); fr['V0']=-sv+(known.eph()[0,3].compute(jd0+.5)-known.eph()[0,3].compute(jd0-.5))/known.AU
def resid(p,data,lo,hi):
    Q=orbit.pack(fr,p,np.zeros(len(p))); O=orbit.Orbits(Q['bary'],Q['jd'],lo,hi,h=8. if hi-lo>400 else 4.); r=[]
    for jd,o,ra,de,sg in data: E,N=f.offsets(O.seen(jd,np.asarray(o))[0],ra,de); r+=[E/sg,N/sg]
    return np.array(r),Q
def bound(p):
    M=orbit.Model.__new__(orbit.Model); M.__dict__.update(fr); X,V=M.state(p); r=np.linalg.norm(X,axis=1); return (V*V).sum(1)<2*orbit.GM/r,r
def horizons(data,lo,hi):
    from zs import state
    T=jd0; b=state(DES,T)
    for _ in range(4): X=b[:3]-s-fr['R0']; dl=np.linalg.norm(X); b=state(DES,T-dl/orbit.C)
    sv2=known.sun_state(T-dl/orbit.C)[1][0]; X=b[:3]-known.sun_state(T-dl/orbit.C)[0][0]-fr['R0']; nn=X/np.linalg.norm(X); W=(b[3:]-sv2-fr['V0'])/dl
    x=np.array([X@e/(X@n),X@q/(X@n),W@e,W@q,np.log(dl),W@n]); r,_=resid(x[None],data,lo,hi); print('published orbit chi2',(r**2).sum().round(1)); return np.tile(x,(24,1))
def sample(data,lo,hi,steps=1500,W=96,seed=1,start=None):
    rng=np.random.default_rng(seed); A=[]
    def lp(p):
        ok,r=bound(p); ok&=(p[:,4]>np.log(5))&(p[:,4]<np.log(300)); out=np.full(len(p),-np.inf); c=np.full(len(p),np.inf)
        if ok.any(): rr,_=resid(p[ok],data,lo,hi); c[ok]=(rr**2).sum(0); out[ok]=-c[ok]/2+3*p[ok,4]+1.5*np.log(r[ok])
        return out,c
    # starts: least squares over 4 parameters for many distances and radial speeds
    P=start
    if P is None and len(sys.argv)>2: P=horizons(data,lo,hi)
    if P is None:
        P=[]
        for d in np.linspace(25,60,24):
            for g in rng.uniform(-2.5e-5,2.5e-5,4):
                x=np.array([0,0,0,0,np.log(d),g*2]); 
                for _ in range(4):
                    st=np.array([1e-6,1e-6,1e-7,1e-7]); X=np.vstack([x]+[x+np.eye(6)[j]*st[j] for j in range(4)]); r,_=resid(X,data,lo,hi); J=(r[:,1:]-r[:,:1])/st; x[:4]-=np.linalg.lstsq(J,r[:,0],rcond=None)[0]
                P.append(x)
        P=np.array(P)
    l,c=lp(P); print('starts chi2',np.sort(c)[:5].round(1)); g=np.argsort(-l)[:max(12,np.isfinite(l).sum()//2)]; P=P[g[rng.integers(len(g),size=W)]]; P=P+rng.normal(size=P.shape)*np.array([3e-7,3e-7,2e-8,2e-8,1e-3,1e-7]); l,c=lp(P); H=W//2; ch=[]; cc=[]
    for s_ in range(steps):
        for a,b in ((slice(0,H),slice(H,None)),(slice(H,None),slice(0,H))):
            A,B=P[a],P[b]; m=len(A)
            if s_%2: j=np.argsort(rng.random((m,len(B))),1)[:,:2]; Y=A+rng.choice([1.,.6,.3],(m,1))*(B[j[:,0]]-B[j[:,1]]); lq=0.
            else: g=(rng.random(m)+1)**2/2; o=B[rng.integers(len(B),size=m)]; Y=o+g[:,None]*(A-o); lq=5*np.log(g)
            nl,nc=lp(Y); y=np.log(rng.random(m))<nl+lq-l[a]; P[a]=np.where(y[:,None],Y,A); l[a]=np.where(y,nl,l[a]); c[a]=np.where(y,nc,c[a])
        if s_>steps//3 and s_%5==0: ch.append(P.copy()); cc.append(c.copy())
    return np.concatenate(ch),np.concatenate(cc)
pc=lambda v:np.percentile(v,[2.5,16,50,84,97.5]).round(3).tolist()
lo,hi=obs[0][0]-30,obs[-1][0]+30; p,c=sample(obs,lo,hi); Q=orbit.pack(fr,p,np.zeros(len(p))); print('Rubin arc alone: chi2 min',c.min().round(1),'median',np.median(c).round(1),'for',2*len(obs),'numbers'); [print('  ',a,pc(Q['el'][a])) for a in ('a','e','i','q','node','r')]
sub=p[np.random.default_rng(0).choice(len(p),4000)]; Q=orbit.pack(fr,sub,np.zeros(len(sub))); O=orbit.Orbits(Q['bary'],Q['jd'],T7-40,hi,h=8.); o=np.asarray(ob7(S['t0'])).ravel(); U,dl,r=O.seen(T7,o); E,N=f.offsets(U,120.8152,2.785); print('January 2019, offset from the peak in degrees: E',pc(E/3600),'N',pc(N/3600),'r',pc(r)); d=np.hypot(E,N)/3600; print('nearest sample deg',d.min().round(3),'share E > -1:',(E/3600>-1).mean())
nr=np.argsort(d)[:5]; print('nearest: ',[(round(float(E[j]/3600),2),round(float(N[j]/3600),3),{k:round(float(Q['el'][k][j]),2) for k in ('a','e','i','r')}) for j in nr])
pickle.dump((fr,p,c),open(D+''+DES.replace(' ','_')+'/chain.pkl','wb'))
# joint: least squares from several starts
rng=np.random.default_rng(3); best=[]; dat=obs+tess; lo2=T7-40; Wt=np.repeat([q[4] for q in dat],2)
for t in range(24):
    x=sub[nr[t%5]].copy() if t<12 else sub[rng.integers(len(sub))].copy(); lam=1e-2; r,_=resid(x[None],dat,lo2,hi); c0=(r**2).sum(); st=np.array([1e-6,1e-6,1e-7,1e-7,1e-3,1e-6])
    for _ in range(40):
        X=np.vstack([x+np.eye(6)[j]*st[j] for j in range(6)]+[x-np.eye(6)[j]*st[j] for j in range(6)]); r,_=resid(np.vstack([x,X]),dat,lo2,hi); J=(r[:,1:7]-r[:,7:])/(2*st)*st; H=J.T@J
        for _ in range(6):
            dx=np.linalg.solve(H+lam*np.diag(np.diag(H)),-J.T@r[:,0])*st; y=x+dx; rn,_=resid(y[None],dat,lo2,hi); cn=(rn**2).sum()
            if cn<c0: x,c0,lam=y,cn,lam/5; break
            lam*=5
        else: break
    best.append((c0,x))
best.sort(key=lambda t:t[0]); c0,x=best[0]; r,Q=resid(x[None],dat,lo2,hi); print('joint fit chi2',[round(float(b[0]),1) for b in best[:6]],'for',2*len(dat),'numbers, bound',bound(x[None])[0]); print({k:round(float(v[0]),3) for k,v in Q['el'].items()}); print('residuals arcsec',(r[:,0]*Wt).round(2).tolist())
