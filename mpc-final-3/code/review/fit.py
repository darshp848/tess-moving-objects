import sys,json,numpy as np,erfa
from jplephem.spk import SPK
from astropy.time import Time
from scipy.stats import chi2 as CH
AU=149597870.7;C=299792.458*86400/AU;GM=2.9591220828411956e-4;AS=206264.80624709636
MASS=GM*np.array([1,1/6023682.155592,1/408523.718658,1/328900.559708,1/3098703.59,1/1047.348625,1/3497.9018,1/22902.951,1/19412.26])
K=SPK.open('rev/de440s.bsp')
STN={'W84':(289.193583,.865097,-.500984),'T14':(204.530444,.941713,.337237)}
EPS=np.radians(84381.448/3600)
def bary(b,jd): return K[0,b].compute(jd)/AU
def read(f):
    R=[];col=None
    for l in open(f).read().split('\n'):
        if l.startswith('permID'): col=l.split('|')
        elif l and l[0] not in '#!': R.append(dict(zip(col,l.split('|'))))
    return R
H=4.0
class Obj:
    def __init__(s,rows):
        s.rows=rows;n=s.n=len(rows)
        t=Time([r['obsTime'].rstrip('Z') for r in rows],scale='utc');s.jd=t.tdb.jd1+t.tdb.jd2;s.utc=t.jd
        ra=np.radians([float(r['ra']) for r in rows]);de=np.radians([float(r['dec']) for r in rows])
        s.u=np.c_[np.cos(de)*np.cos(ra),np.cos(de)*np.sin(ra),np.sin(de)]
        s.E=np.c_[-np.sin(ra),np.cos(ra),0*ra];s.N=np.c_[-np.sin(de)*np.cos(ra),-np.sin(de)*np.sin(ra),np.cos(de)]
        s.sg=np.c_[[float(r['rmsRA']) for r in rows],[float(r['rmsDec']) for r in rows]]
        # observer
        o=np.zeros((n,3))
        for i,r in enumerate(rows):
            lon,rc,rs=STN[r['stn']];tt=t.tt[i]
            g=erfa.gst06a(t.jd1[i],t.jd2[i],tt.jd1,tt.jd2)+np.radians(lon)
            v=np.array([rc*np.cos(g),rc*np.sin(g),rs])*6378.137/AU
            o[i]=erfa.pnm06a(tt.jd1,tt.jd2).T@v
        s.obs=o+(bary(3,s.jd)+K[3,399].compute(s.jd)/AU).T
        s.night=np.r_[0,np.cumsum(np.diff(s.jd)>0.5)]
        s.group=np.r_[0,np.cumsum(np.diff(s.jd)>60)]
        s.off=np.zeros((n,2))
    def grid(s,t0,lo,hi):
        s.t0=t0;s.kb=int(np.ceil((t0-lo+60)/H))+1;s.kf=int(np.ceil((hi-t0+10)/H))+1
        m=np.arange(-2*s.kb,2*s.kf+1);tt=t0+m*H/2
        s.P=np.stack([bary(10,tt).T]+[bary(b,tt).T for b in range(1,9)],1)  # (M,9,3)
    def acc(s,x,m):
        d=x[:,None,:]-s.P[m+2*s.kb][None];r3=(d*d).sum(-1)**1.5
        return -(MASS[None,:,None]*d/r3[...,None]).sum(1)
    def prop(s,X0,V0):
        k=X0.shape[0];nn=s.kb+s.kf+1;X=np.empty((nn,k,3));V=np.empty((nn,k,3));X[s.kb]=X0;V[s.kb]=V0
        for sgn,cnt in((1,s.kf),(-1,s.kb)):
            x=X0.copy();v=V0.copy();h=sgn*H
            for j in range(cnt):
                m=2*sgn*j
                a1=s.acc(x,m);a2=s.acc(x+h/2*v+h*h/8*a1,m+sgn);x3=x+h/2*v+h*h/8*a1  # RKN-like classical RK4
                k1x=v;k1v=a1;k2x=v+h/2*k1v;k2v=s.acc(x+h/2*k1x,m+sgn);k3x=v+h/2*k2v;k3v=s.acc(x+h/2*k2x,m+sgn);k4x=v+h*k3v;k4v=s.acc(x+h*k3x,m+2*sgn)
                x=x+h/6*(k1x+2*k2x+2*k3x+k4x);v=v+h/6*(k1v+2*k2v+2*k3v+k4v)
                X[s.kb+sgn*(j+1)]=x;V[s.kb+sgn*(j+1)]=v
        return X,V
    def model(s,Pm):
        """Pm (k,6) barycentric equatorial states at t0 -> unit vectors (k,n,3)"""
        X,V=s.prop(Pm[:,:3].copy(),Pm[:,3:].copy());k=Pm.shape[0];out=np.empty((k,s.n,3));ar=np.arange(k)
        for i in range(s.n):
            lt=np.zeros(k)
            for _ in range(3):
                te=(s.jd[i]-lt-s.t0)/H+s.kb;j=np.floor(te).astype(int);f=(te-j)[:,None]
                x0=X[j,ar];x1=X[j+1,ar];v0=V[j,ar]*H;v1=V[j+1,ar]*H
                x=(2*f**3-3*f**2+1)*x0+(f**3-2*f**2+f)*v0+(-2*f**3+3*f**2)*x1+(f**3-f**2)*v1
                d=x-s.obs[i];rr=np.sqrt((d*d).sum(1));lt=rr/C
            out[:,i]=d/rr[:,None]
        return out
    def miss(s,Pm):
        u=s.model(Pm);d=s.u[None]-u
        return np.stack([(d*s.E[None]).sum(-1),(d*s.N[None]).sum(-1)],-1)*AS+s.off[None]   # (k,n,2) observed - computed
    STEP=np.array([1e-5]*3+[1e-8]*3)
    def jac(s,p):
        Pm=np.vstack([p+np.eye(6)[j]*s.STEP[j]*sg for j in range(6) for sg in(1,-1)]);m=s.miss(Pm)
        return np.stack([-(m[2*j]-m[2*j+1])/2/s.STEP[j] for j in range(6)],-1)   # d(computed)/dp (n,2,6)
    def fit(s,p,use=None,it=30,sg=None):
        use=np.ones(s.n,bool) if use is None else use;sg=s.sg if sg is None else sg;w=1/sg[use];lam=1e-4;p=p.copy()
        r=s.miss(p[None])[0][use]*w;c=(r*r).sum()
        for _ in range(it):
            J=(s.jac(p)[use]*w[:,:,None]).reshape(-1,6);sc=1/np.sqrt((J*J).sum(0));Js=J*sc;A=Js.T@Js;b=Js.T@r.ravel()
            done=False
            for _ in range(8):
                dp=np.linalg.solve(A+lam*np.eye(6),b)*sc;q=p+dp
                try:
                    r2=s.miss(q[None])[0][use]*w;c2=(r2*r2).sum()
                except Exception: c2=np.inf
                if np.isfinite(c2) and c2<c: 
                    done=(c-c2)<1e-7 and lam<=1e-6;p,r,c=q,r2,c2;lam=max(lam/10,1e-9);break
                lam*=10
            else: break
            if done: break
        J=(s.jac(p)[use]*w[:,:,None]).reshape(-1,6);sc=1/np.sqrt((J*J).sum(0));cov=np.linalg.inv((J*sc).T@(J*sc))*np.outer(sc,sc)
        return p,c,cov
    def start(s):
        best=None;i0=np.argmin(abs(s.jd-s.t0));i1=0;i2=s.n-1
        for rho in np.geomspace(8,150,14):
            x1=s.obs[i1]+rho*s.u[i1];x2=s.obs[i2]+rho*s.u[i2];v=(x2-x1)/(s.jd[i2]-s.jd[i1]);x=x1+v*(s.t0-s.jd[i1])
            try: p,c,_=s.fit(np.r_[x,v],it=12)
            except Exception as e: continue
            if best is None or c<best[1]: best=(p,c)
        return s.fit(best[0],it=40)
def elements(s,p):
    sun=bary(10,s.t0);sv=(bary(10,s.t0+.5)-bary(10,s.t0-.5))
    R=np.array([[1,0,0],[0,np.cos(EPS),np.sin(EPS)],[0,-np.sin(EPS),np.cos(EPS)]]);r=R@(p[:3]-sun);v=R@(p[3:]-sv)
    h=np.cross(r,v);rn=np.linalg.norm(r);e=np.cross(v,h)/GM-r/rn;en=np.linalg.norm(e);a=1/(2/rn-v@v/GM);i=np.arccos(h[2]/np.linalg.norm(h));nd=np.array([-h[1],h[0],0]);O=np.arctan2(nd[1],nd[0])%(2*np.pi)
    w=np.arccos(np.clip(nd@e/np.linalg.norm(nd)/en,-1,1));w=2*np.pi-w if e[2]<0 else w;nu=np.arccos(np.clip(e@r/en/rn,-1,1));nu=2*np.pi-nu if r@v<0 else nu
    if en<1:
        Ea=2*np.arctan2(np.sqrt(1-en)*np.sin(nu/2),np.sqrt(1+en)*np.cos(nu/2));M=np.degrees(Ea-en*np.sin(Ea))%360
    else: M=None
    return dict(a_au=a,e=en,i_deg=np.degrees(i),node_deg=np.degrees(O),peri_deg=np.degrees(w),M_deg=M,q_au=a*(1-en),epoch_jd_tdb=s.t0,r_au=rn)
def summ(s,p,c,use=None):
    use=np.ones(s.n,bool) if use is None else use;z=s.miss(p[None])[0]/s.sg;dof=2*use.sum()-6
    return dict(n=int(use.sum()),nights=int(len(set(s.night[use]))),chi2=float(c),dof=int(dof),chance=float(CH.sf(c,dof)),largest_resid_sigma=float(abs(z[use]).max()),rms_arcsec=float(np.sqrt(((z*s.sg)[use]**2).mean())))
def run(name):
    O=read(f'rev/old/{name}.psv');A=read(f'rev/added/{name}.psv');allr=sorted(O+A,key=lambda r:r['obsTime']);isadd=np.array([r in A for r in allr])
    s=Obj(allr);t0=np.round(s.jd[~isadd].mean());s.grid(t0,s.jd.min(),s.jd.max());out=dict(object=name)
    pj,cj,covj=s.start();out['joint']=summ(s,pj,cj);out['joint']['elements']=elements(s,pj)
    po,co,covo=s.fit(pj,use=~isadd);out['old']=summ(s,po,co,~isadd);out['old']['elements']=elements(s,po)
    # check start grid on old alone too (independent start) skipped for time
    J=s.jac(po);m=s.miss(po[None])[0];rows=[]
    for i in np.where(isadd)[0]:
        Kc=J[i]@covo@J[i].T;e=np.sqrt(np.diag(Kc));w=np.hypot(e,s.sg[i]);rows.append(dict(sub=allr[i]['obsSubID'],t=allr[i]['obsTime'],miss_E_N=m[i].round(3).tolist(),pred_err=e.round(3).tolist(),z=(m[i]/w).round(2).tolist(),chi2_2d=float(m[i]@np.linalg.solve(Kc+np.diag(s.sg[i]**2),m[i]))))
    out['added_vs_old_orbit']=rows;print(json.dumps(out,indent=1,default=float),flush=True)
    # joint residuals
    z=s.miss(pj[None])[0]/s.sg;out['joint_resid_sigma']=[dict(sub=r['obsSubID'],t=r['obsTime'][:10],added=bool(a),z=zz.round(2).tolist()) for r,a,zz in zip(allr,isadd,z)]
    # leave each night out
    lo=[]
    for nt in sorted(set(s.night)):
        o=s.night==nt;p,c,cov=s.fit(pj,use=~o);J=s.jac(p);m=s.miss(p[None])[0];zz=[]
        for i in np.where(o)[0]:
            e=np.sqrt(np.diag(J[i]@cov@J[i].T));zz.append((m[i]/np.hypot(e,s.sg[i])).round(2).tolist())
        dof=2*(~o).sum()-6;lo.append(dict(night=allr[np.where(o)[0][0]]['obsTime'][:10],n=int(o.sum()),added=bool(isadd[o].all()),chi2=float(c),dof=int(dof),chance=float(CH.sf(c,dof)),z_left_out=zz,max_abs_z=float(np.abs(zz).max()),a=elements(s,p)['a_au']))
    out['leave_night_out']=lo
    # group rule
    f=max(1,np.sqrt(cj/(2*s.n-6)));w=1/(s.sg*f);Jm=s.jac(pj);gs=[]
    for g in sorted(set(s.group)):
        o=s.group==g;E=np.zeros((s.n,2,2));E[o,0,0]=w[o,0];E[o,1,1]=w[o,1];M=np.c_[(Jm*w[:,:,None]).reshape(-1,6),E.reshape(-1,2)];sc=1/np.sqrt((M*M).sum(0));V=np.linalg.pinv((M*sc).T@(M*sc),rcond=1e-14)*np.outer(sc,sc)
        ev,evec=np.linalg.eigh(V[6:,6:]);lim=3*np.sqrt(ev[1]);ang=np.arctan2(evec[1,1],evec[0,1]);rises=[]
        for a in list(np.radians(np.arange(0,360,30)))+[ang,ang+np.pi]:
            d=10*np.array([np.cos(a),np.sin(a)]);s.off=d*o[:,None];dp=V[:6,6:]@np.linalg.solve(V[6:,6:],d);best=np.inf
            for st in(pj-dp,pj+dp,pj):
                try: q=s.fit(st,it=40)
                except Exception: continue
                best=min(best,q[1])
            rises.append(float(best-cj))
        s.off=np.zeros((s.n,2));lin=float(100/ev[1]/f**2)
        gs.append(dict(group=allr[np.where(o)[0][0]]['obsTime'][:10],last=allr[np.where(o)[0][-1]]['obsTime'][:10],n=int(o.sum()),nights=int(len(set(s.night[o]))),linear_3sigma_shift_arcsec=float(lim),least_rise_chi2_10arcsec=min(rises),linear_rise_worst=lin,passes=bool(lim<=10 and min(rises)>9)))
    out['groups']=gs;out['n_groups']=len(gs);out['error_scale_used']=float(f)
    json.dump(out,open(f'rev/work/fit_{name}.json','w'),indent=1,default=float);print(name,'DONE',flush=True)
if __name__=='__main__': run(sys.argv[1])
