"""Orbit through ground places, TESS track as a weak extra. Gauss-Newton in the parameters of the TESS cloud, many starts."""
import sys,json,pickle,numpy as np
sys.path[:0]=['/home/user/fu','/home/user/tess-moving-objects/results/followup/code_d/s7']
from search import followup as f,known,orbit; from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as u
D='/home/user/data/fu/s0007_1_3_slow_1666_1976/'; h,S=pickle.load(open(D+'orbit.pkl','rb')); T7=2457000+S['t0']; m0=T7-2400000.5; fr=S['frame']; M=orbit.Model.__new__(orbit.Model); M.__dict__.update(fr)
def ground(mjd,site='decam'):
    t=Time(mjd,format='mjd',scale='utc'); jd=t.tdb.jd; s=f.SITE[site]; return jd,(known.eph()[0,3].compute(jd)+known.eph()[3,399].compute(jd))/known.AU+EarthLocation.from_geodetic(s[0]*u.deg,s[1]*u.deg,s[2]*u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au)
_ob=known.tess(7); _b=S['best']; _O=orbit.Orbits(_b['bary'],_b['jd'],T7-40,T7+40); TESS=[]
for dt in (-11,-4,4,11): o=np.asarray(_ob(S['t0']+dt)).ravel(); a,d=known.unit2sky(_O.seen(T7+dt,o)[0]); TESS.append((T7+dt,o,float(a[0]),float(d[0]),5.))
def model(p,data):
    Q=orbit.pack(fr,p,np.zeros(len(p))); js=[q[0] for q in data]; O=orbit.Orbits(Q['bary'],Q['jd'],min(js+[T7])-20,max(js+[T7])+20,h=4.); r=[]
    for jd,o,ra,de,sg in data: E,N=f.offsets(O.seen(jd,np.asarray(o))[0],ra,de); r+=[E/sg,N/sg]
    return np.array(r),Q
def fit(places,tess=True,starts=None,n=16,it=30,seed=0):
    """places: (mjd middle, ra, dec, sigma) from DECam"""
    data=[(*ground(q[0]),q[1],q[2],q[3]) for q in places]+(TESS if tess else []); rng=np.random.default_rng(seed)
    X0=starts if starts is not None else S['chain'][rng.integers(len(S['chain']),size=4000)]
    r,_=model(X0,data); c=(r**2).sum(0); X=X0[np.argsort(c)[:n]].copy(); st=np.array([1e-7,1e-7,1e-8,1e-8,1e-4,1e-7]); out=[]
    for x in X:
        lam=1e-3; c0=(model(x[None],data)[0]**2).sum()
        for _ in range(it):
            Y=np.vstack([x]+[x+np.eye(6)[j]*st[j] for j in range(6)]+[x-np.eye(6)[j]*st[j] for j in range(6)]); r,_=model(Y,data); J=(r[:,1:7]-r[:,7:])/2; H=J.T@J; g=J.T@r[:,0]; ok=False
            for _ in range(8):
                dx=np.linalg.solve(H+lam*np.diag(np.diag(H)+1e-12),-g)*st; cn=(model((x+dx)[None],data)[0]**2).sum()
                if cn<c0: ok=True; break
                lam*=6
            if not ok: break
            done=c0-cn<1e-5; x,c0,lam=x+dx,cn,lam/8
            if done: break
        Y=np.vstack([x+np.eye(6)[j]*st[j] for j in range(6)]+[x-np.eye(6)[j]*st[j] for j in range(6)]); r,_=model(Y,data); J=(r[:,:6]-r[:,6:])/2; C=np.linalg.inv(J.T@J)*np.outer(st,st); out.append((c0,x,C))
    out.sort(key=lambda t:t[0]); return out,data
def report(o,data,npl):
    c0,x,C=o; r,Q=model(x[None],data); el=Q['el']; dr=np.random.default_rng(1).multivariate_normal(x,C,4000); V=M.state(dr); b=(V[1]**2).sum(1)<2*orbit.GM/np.linalg.norm(V[0],axis=1); e2=orbit.pack(fr,dr[b],np.zeros(b.sum()))['el']; print('chi2 %.1f, ground part %.1f for %d numbers'%(c0,(r[:2*npl]**2).sum(),2*npl)); print('  ',{k:(round(float(el[k][0]),3),'+-',round(float(1.48*np.median(abs(e2[k]-np.median(e2[k])))),3)) for k in ('a','e','i','q','node','peri','r')},'share bound',b.mean().round(2)); sg=np.repeat([d[4] for d in data],2); print('   residuals "',(r[:,0]*sg).reshape(-1,2).round(2).tolist()); return dr[b]
P1=[(58408.36556+162/2/86400,121.901188,3.107640,.15),(58425.31522+141/2/86400,121.943879,2.961017,.12),(58426.26353+71/2/86400,121.942611,2.953661,.12),(58511.21041,120.644677,2.817535,.08)]
if __name__=='__main__':
    for t in (True,False):
        o,data=fit(P1,t); print('== TESS used' if t else '== ground only','; chi2 of the best starts',[round(q[0],1) for q in o[:8]]); s=report(o[0],data,4)
        if t: pickle.dump((o[0],s),open(D+'fit1.pkl','wb')); best=s
    C=f.Cloud.__new__(f.Cloud); s=best[:1500]; Q=orbit.pack(fr,s,np.zeros(len(s))); C.O=orbit.Orbits(Q['bary'],Q['jd'],T7-3400,T7+2600,h=8.); C.T0=T7
    for nm,t in (('17 Oct g',58408.31779+100/86400),('27 Jan i',58510.18319)): ra,de,L,W=C.middle(t,'decam'); print(nm,'%.6f %.6f'%(ra,de),'length, width "',round(L*60,2),round(W*60,2),'the 27 Jan bump from there',np.round(f.offsets(known.sky2unit(120.66728-1.46/3600/.99879,2.81379-3.98/3600)[:,None],ra,de),2).tolist() if 'Jan' in nm else '')
    for d in (-3300,-2200,-1750,-1480,-1370,-1050,-430,-340,365,730,1100,1500,1900,2300,2500): ra,de,L,W=C.middle(m0+d); print(d,Time(m0+d,format='mjd').iso[:10],round(ra,4),round(de,4),'length, width "',round(L*60,1),round(W*60,1))
