"""Peak follow-up, shared code: orbit clouds, six-parameter fits, topocentric predictions, viewer lists, image test. PK=P or Q in the environment."""
import sys,os,re,io,json,gzip,time,warnings,numpy as np; warnings.filterwarnings('ignore')
sys.path[:0]=['/home/user/work/lead','/home/user/tess-moving-objects/tools/c']
import link,ephem,archives as A
from jplephem.spk import SPK; from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as U
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter,maximum_filter,binary_dilation; from scipy.optimize import least_squares
from concurrent.futures import ThreadPoolExecutor
W='/home/user/work/fu_s3b/'; AU=ephem.AU; K=SPK.open('/home/user/work/de440s.bsp'); PKN=os.environ.get('PK','P')
TG=np.arange(2452000.5,2461700.5,1.); PG=np.stack([K[0,i].compute(TG).T for i in (10,5,6,7,8)],1)/AU
SITE=dict(decam=(-70.8065,-30.1690,2207),cfht=(-155.4689,19.8253,4204),geo=None)
L_=dict(P=dict(ra=16.94192,dec=-13.06126,rate_ra=-74.81,rate_dec=-27.12,sigma_pos=5.,sigma_rate=.8),Q=dict(ra=13.97703,dec=-16.94963,rate_ra=-68.06,rate_dec=-33.85,sigma_pos=4.,sigma_rate=.5))[PKN]
TR=[dict(id='s3-1-1-'+PKN,sector=3,line=dict(start=2458382.105,stop=2458409.334,**L_))]; D=link.Data(TR); T0=D.t0
def geo(jd): return (K[0,3].compute(jd)+K[3,399].compute(jd))[:3]/AU
def obs(mjd,site='decam'):
    t=Time(mjd,format='mjd',scale='utc'); jd=t.tdb.jd; l=SITE[site]; g=geo(jd)
    return (jd,g) if l is None else (jd,g+EarthLocation.from_geodetic(l[0]*U.deg,l[1]*U.deg,l[2]*U.m).get_gcrs_posvel(t)[0].xyz.to_value(U.au))
def mj(s): return Time(s).mjd
def sky(p,eps):
    p=np.atleast_2d(p); j=np.array([e[0] for e in eps],float); o=np.array([e[1] for e in eps]); s=np.argsort(j); out=np.empty((len(j),2,len(p)))
    for i,q in enumerate(p):
        u=link.model(np.asarray(q,float),D.F,D.o0,T0,j[s],o[s],TG[0],PG,link.MASS); out[s,0,i]=np.degrees(np.arctan2(u[:,1],u[:,0]))%360; out[s,1,i]=np.degrees(np.arcsin(u[:,2]))
    return out
def els(p): return {k:np.array([link.elements(D,q)[k] for q in np.atleast_2d(p)]) for k in ('r','a','e','q','i')}
def state(p):
    rho=1/p[4]; u=p[0]*D.F[0]+p[1]*D.F[1]+D.F[2]; x=D.o0+rho*u; v=rho*(p[2]*D.F[0]+p[3]*D.F[1])+rho*p[5]*u; k=int(round(T0-TG[0]))
    return dict(bary=[float(c) for c in (*x,*v)],el={a:float(b) for a,b in A.state_to_elements(x-PG[k,0],v-(PG[k+1,0]-PG[k-1,0])/2,T0-2400000.5).items()})
# ---- cloud: random distance and radial speed, the other four numbers solved with noise
def white(p,G,tr=True):
    r=[D.white(D.pred(p)-D.Y)] if tr else []
    if G:
        s=sky(p,[g[-1] for g in G])[:,:,0]; g=np.array([x[1:4] for x in G]); c=np.cos(np.radians(g[:,1])); r+=[(s[:,0]-g[:,0])*c*3600/g[:,2],(s[:,1]-g[:,1])*3600/g[:,2]]
    return np.concatenate(r)
def cloud(G=(),n=1500,seed=0,rlim=(5,100),ntry=60000,tr=True,gdlim=1.):
    G=[(*g[:5],obs(g[0],g[4])) for g in G]; rng=np.random.default_rng(seed); P=[]; m0=None; ln=np.log(np.array(rlim)); st=np.array([1e-6,1e-6,1e-8,1e-8]); k=0
    while len(P)<n and k<ntry:
        k+=1; g=1/np.exp(rng.uniform(*ln)); p=np.array([0,0,0,0,g,rng.uniform(-gdlim,gdlim)*np.sqrt(2*link.GM*g)*g])
        for it in range(4):
            r=white(p,G,tr)
            if it<3: J=np.stack([(white(p+np.r_[np.eye(4)[j]*st[j],0,0],G,tr)-r)/st[j] for j in range(4)],1); p[:4]-=np.linalg.lstsq(J,r,rcond=None)[0]
        c=r@r; m0=c if m0 is None or c<m0 else m0
        if rng.random()>np.exp(-(c-m0)/2): continue
        p=p.copy(); p[:4]+=np.linalg.cholesky(np.linalg.inv(J.T@J))@rng.normal(size=4)
        if link.elements(D,p)['e']<1: P.append(p)
    print('  cloud: tries',k,'kept',len(P),'best chi2 %.2f for %d numbers'%(m0,(4 if tr else 0)+2*len(G))); return np.array(P)
STEP=np.array([1e-6,1e-6,1e-8,1e-8,1e-6,1e-8])
def fit(G,p,tr=True,it=40,quiet=False,lab=''):
    G=[(*g[:5],obs(g[0],g[4])) for g in G]; res=lambda p:np.r_[white(p,G,tr),p[5]/(np.sqrt(2*link.GM*p[4])*p[4])]; lam=1e-3; r=res(p)
    jac=lambda p,r:np.stack([(res(p+np.eye(6)[k]*STEP[k])-r)/STEP[k] for k in range(6)],1)
    for _ in range(it):
        J=jac(p,r); H=J.T@J; g=J.T@r; c=r@r; ok=False
        for _ in range(9):
            q=p-np.linalg.solve(H+lam*np.diag(np.diag(H)),g); rq=res(q) if 1e-3<q[4]<.5 else None
            if rq is not None and np.isfinite(rq@rq) and rq@rq<c: d=c-rq@rq; p,r,lam=q,rq,lam/10; ok=True; break
            lam*=7
        if not ok or d<1e-4: break
    J=jac(p,r); s=np.sqrt((J**2).sum(0)); C=np.linalg.inv((J/s).T@(J/s))/np.outer(s,s); c2=float((r[:-1]**2).sum()); n=len(r)-1
    if not quiet: b=els(p); d=els(draw(p,C,200)); print('**',lab,'chi2 %.2f for %d numbers'%(c2,n),{k:'%.4f +- %.4f'%(b[k][0],np.std(d[k])) for k in b},flush=True)
    return p,C,c2,r
def draw(p,C,n=400,seed=0): L=np.sqrt(np.diag(C)); return p+np.random.default_rng(seed).multivariate_normal(np.zeros(6),C/np.outer(L,L),n)*L
def pred(P,times,site='decam',mid=None):
    out=[]
    for q in sky(P if mid is None else np.r_[mid[None],P],[obs(t,site) for t in times]):
        m=np.median(q,1) if mid is None else q[:,0]; c=np.cos(np.radians(m[1])); e=np.stack([(q[0]-m[0])*c,q[1]-m[1]])*3600; out.append((float(m[0]),float(m[1]),np.cov(e)))
    return out
# ---- viewer
def lst(ra,de,layer='ls-dr10'):
    t=A.get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer=layer)).text; out=[]
    for b in re.split(r'(?=CCD\s*<a)',t)[1:]:
        m=re.search(r'/viewer/ccd/(ls-dr1\d[\w-]*)/(decam-\d+-\w+)\.xhtml',b); k=re.search(r'c4d_\d{6}_\d{6}',b); tx=re.sub('<[^>]*>',' ',b); f=re.search(r'decam\s+(\w+)\s+\d+',tx); s=re.search(r'([\d.]+)\s*sec',tx); j=re.search(r'MJD\s*([\d.]+)',tx)
        if m and k and f and s and j: out.append(dict(layer=m.group(1),chip=m.group(2),image=k.group(0),band=f.group(1),exp=float(s.group(1)),mjd=float(j.group(1))+float(s.group(1))/172800))
    return out
def lst2(ra,de):
    o={}
    for l in ('ls-dr10','ls-dr11'):
        for x in lst(ra,de,l): o.setdefault(x['image'],x)
    return list(o.values())
import ctypes,gc
def trim(): gc.collect(); ctypes.CDLL('libc.so.6').malloc_trim(0)
def load(x):
    b=A.get(f"https://www.legacysurvey.org/viewer/image-data/{x['layer']}/{x['chip']}",timeout=120).content; b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b; f=fits.open(io.BytesIO(b)); h=f[-1]; return np.array(h.data,'f4'),WCS(h.header),f
def smap(x,keep=False):
    a,w,_=load(x); del _; bad=~np.isfinite(a)|(a==0); n=128
    for y in range(0,a.shape[0],n):
        for z in range(0,a.shape[1],n):
            q=a[y:y+n,z:z+n]; g=~bad[y:y+n,z:z+n]; q-=np.median(q[g]) if g.sum()>50 else 0
    a[bad]=0; trim(); G=gaussian_filter(a,1.7); sd=1.48*np.median(abs(G[::2,::2][~bad[::2,::2]])); G/=sd; e=25; bd=binary_dilation(bad,iterations=4); bd[:e]=bd[-e:]=True; bd[:,:e]=bd[:,-e:]=True; return G,w,(a if keep else None),bd,sd
def fitpsf(a,x,y,n=10):
    X,Y=int(round(x)),int(round(y))
    if min(X,Y)<n: return None
    s=a[Y-n:Y+n+1,X-n:X+n+1].astype(float)
    if s.shape!=(2*n+1,2*n+1): return None
    yy,xx=np.mgrid[-n:n+1,-n:n+1]; md=np.median(s); e=1.48*np.median(abs(s-md))
    if e==0: return None
    m=lambda p:p[0]*(1+((xx-p[1])**2+(yy-p[2])**2)/p[3]**2/3)**-3+p[4]; q=[max(s[n-1:n+2,n-1:n+2].max()-md,e),x-X,y-Y,2.2,md]
    r=least_squares(lambda p:((m(p)-s)/np.sqrt(e**2+np.maximum(s-md,0)*.25)).ravel(),q,x_scale=np.maximum(np.abs(q),.3),loss='soft_l1'); return X+r.x[1],Y+r.x[2],abs(r.x[3]),r.x[0],np.sqrt(np.diag(np.linalg.pinv(r.jac.T@r.jac)))
def cat(ra,de,dr=.075,dd=.06):
    """Legacy DR10 catalog from the viewer (the Data Lab service was out of connections)."""
    f=W+f'img/cat_{ra:.3f}_{de:.3f}.npy'
    if not os.path.exists(f):
        b=A.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits',dict(ralo=ra-dr,rahi=ra+dr,declo=de-dd,dechi=de+dd),timeout=120).content; h=fits.open(io.BytesIO(b))[1].data
        names={n.lower():n for n in h.names}; o=np.zeros(len(h),dtype=[(n,'f8') for n in ('ra','dec','flux_g','flux_r','flux_i','flux_z')]+[('type','U4')])
        for n in o.dtype.names: o[n]=[str(v).strip() for v in h[names[n]]] if n=='type' else h[names[n]]
        np.save(f,o)
    return np.load(f)
def calib(G,w,a,band,ra,de):
    Kt=cat(ra,de); f=Kt['flux_'+band]; ok=(Kt['type']=='PSF')&(f>8)&(f<400); st=[]
    for r in Kt[ok][:200]:
        x,y=map(float,w.all_world2pix(r['ra'],r['dec'],0))
        if 30<x<a.shape[1]-30 and 30<y<a.shape[0]-30:
            q=fitpsf(a,x,y)
            if q and q[3]/q[4][0]>10 and 1<q[2]<6: st.append((q[2],r['flux_'+band]/G[int(round(q[1])),int(round(q[0]))],q[0]-x,q[1]-y))
    m=np.median(np.array(st),0); return dict(width=float(m[0]),ns=float(m[1]),n=len(st),dx=float(m[2]),dy=float(m[3]),depth=float(22.5-2.5*np.log10(5*m[1])))
DEPTH=dict(P=dict(g=23.7,r=23.0,i=22.7,z=22.4),Q=dict(g=24.0,r=23.3,i=23.0,z=22.7))[PKN]
def test(x,ra,de,cv,nshift=50,nother=8,nmin=3,verbose=True):
    """The written test for one chip x (entry of lst) and one predicted place. Returns results; prints a record."""
    cv=np.array(cv,float)+np.eye(2)*.04; iv=np.linalg.inv(cv); c=np.cos(np.radians(de)); b=x['band']; G,w,a,bd,sd=smap(x,True); ny,nx=G.shape
    cr,cd=map(float,w.all_pix2world(nx/2,ny/2,0)); cal=calib(G,w,a,b,cr,cd); print('==',x['image'],x['chip'],x['layer'],b,'mid MJD %.5f'%x['mjd'],{k:round(v,3) for k,v in cal.items()},'COUNTS' if cal['depth']>=DEPTH.get(b,99) else 'too shallow to count',flush=True)
    yy,xx=np.where((G==maximum_filter(G,7))&(G>=5)&~bd); rr,dd=w.all_pix2world(xx-cal['dx'],yy-cal['dy'],0); E=(rr-ra)*c*3600; N=(dd-de)*3600
    chi=lambda e,n,o=(0,0):iv[0,0]*(e-o[0])**2+2*iv[0,1]*(e-o[0])*(n-o[1])+iv[1,1]*(n-o[1])**2
    g=np.random.default_rng(0).multivariate_normal([0,0],cv,3000); X,Y=w.all_world2pix(ra+g[:,0]/c/3600,de+g[:,1]/3600,0); X=np.round(X).astype(int);Y=np.round(Y).astype(int); on=(X>=0)&(X<nx)&(Y>=0)&(Y<ny); s=np.zeros(len(X),bool); s[on]=~bd[Y[on],X[on]]; share=float(s.mean())
    J=np.where(chi(E,N)<5.99)[0]; rng=np.random.default_rng(1); O=[]; tries=0; far=min(400,max(150,3*np.sqrt(cv.max())+100))
    while len(O)<nshift and tries<40000:
        tries+=1; r0,d0=w.all_pix2world(rng.uniform(25,nx-25),rng.uniform(25,ny-25),0); o=((r0-ra)*c*3600,(d0-de)*3600)
        if chi(*o)>24 and np.hypot(*o)<far: O.append(o)
    if len(O)<nshift: print('  only',len(O),'shifted places fit')
    S=[np.where(chi(E,N,o)<5.99)[0] for o in O]; al=np.unique(np.concatenate([J]+S)).astype(int) if len(S) else J
    # other nights: lists at the place and at sources needed
    L={}; pts=[(ra,de)]+[(rr[j],dd[j]) for j in al[:: max(1,len(al)//4)]]
    for p in pts[:6]:
        for l in lst2(*p): 
            if abs(l['mjd']-x['mjd'])>.6 and l['band'] in 'griz': L.setdefault(l['image'],{})[l['chip']]=l
    Kt=cat(cr,cd); fl=G[yy,xx]*cal['ns']; fixed=np.zeros(len(E),bool)
    for j in al:
        q=np.hypot((Kt['ra']-rr[j])*c,Kt['dec']-dd[j])*3600<1.; fixed[j]=q.any() and np.nansum(Kt['flux_'+b][q])>.5*fl[j]
    n=np.zeros(len(E),int); m2=np.full(len(E),-9.); m1=m2.copy(); tot=np.zeros(len(E)); used=[]; need=np.array([j for j in al if not fixed[j]],int); m1[fixed]=m2[fixed]=99.
    first=sorted(L.values(),key=lambda v:(next(iter(v.values()))['band']!=b,-{'g':2,'r':3,'i':4,'z':1}[next(iter(v.values()))['band']],-next(iter(v.values()))['exp']))
    jobs=[l for v in first[:22] for l in v.values()]
    def one(l):
        if not len(need) or (n[need]>=nother).all(): return None
        try: g2,w2,_,b2,_=smap(l)
        except Exception as e: return l,None,repr(e)[:60]
        X,Y=w2.all_world2pix(rr[need],dd[need],0); r=[]
        for j,p,q in zip(need,np.round(X).astype(int),np.round(Y).astype(int)):
            if 3<=p<g2.shape[1]-3 and 3<=q<g2.shape[0]-3 and not b2[q,p]: r.append((j,float(g2[q-2:q+3,p-2:p+3].max()),float(g2[q-1:q+2,p-1:p+2].max()),float(g2[q,p])))
        return l,r,None
    with ThreadPoolExecutor(2) as ex:
        for z in ex.map(one,jobs):
            if z is None: continue
            if z[1] is None: print('  other image failed',z[0]['image'],z[2]); continue
            used.append(z[0]['image']+z[0]['band'])
            for j,u2,u1,u0 in z[1]:
                if n[j]<nother: m2[j]=max(m2[j],u2); m1[j]=max(m1[j],u1); tot[j]+=u0; n[j]+=1
    R={}
    def judge(j):
        if j not in R:
            p=fitpsf(a,xx[j],yy[j]); wd=p[2]/cal['width'] if p else np.nan; r1,d1=map(float,w.all_pix2world(p[0]-cal['dx'],p[1]-cal['dy'],0)) if p else (rr[j],dd[j]); mean=tot[j]/np.sqrt(max(n[j],1))
            R[j]=dict(image=x['image'],layer=x['layer'],chip=x['chip'],band=b,mjd=x['mjd'],ra=r1,dec=d1,E=float(E[j]),N=float(N[j]),chi2=float(chi(E[j],N[j])),sn=float(G[yy[j],xx[j]]),mag=float(22.5-2.5*np.log10(G[yy[j],xx[j]]*cal['ns'])),width=float(wd),n=int(n[j]),m1=float(m1[j]),m2=float(m2[j]),mean=float(mean),depth=cal['depth'],perr=float(np.hypot(p[4][1],p[4][2])/1.41*.262) if p else 1.,ok=bool(n[j]>=nmin and m1[j]<3.5 and mean<3.5 and .75<wd<1.35))
        return R[j]
    out=[judge(j) for j in J]; ct=[sum(judge(j)['ok'] for j in s) for s in S]
    print('  region 1 sigma E %.1f N %.1f; share on good pixels %.2f; %d other-night chips; sources %d, passing %d; control %d of %d shifted places pass (%d sources)'%(cv[0,0]**.5,cv[1,1]**.5,share,len(used),len(J),sum(d['ok'] for d in out),sum(c_>0 for c_ in ct),len(O),sum(ct)))
    for d in sorted(out,key=lambda d:(not d['ok'],d['m1'])):
        if d['ok'] or d['m1']<8: print('   ','PASS' if d['ok'] else 'no  ','E %.1f N %.1f chi2 %.2f S/N %.1f mag %.2f width %.2f, others: 1px %.1f 2px %.1f mean %.1f of %d  %.6f %.6f'%tuple(d[q] for q in('E','N','chi2','sn','mag','width','m1','m2','mean','n','ra','dec')),flush=True)
    return dict(image=x['image'],share=share,depth=cal['depth'],counts=cal['depth']>=DEPTH.get(b,99),sources=out,control=[sum(c_>0 for c_ in ct),len(O)],used=used)
def cover(P,a0,a1,step=1.,nq=5,near=.8,layers=('ls-dr10','ls-dr11'),mid=None):
    """Viewer exposures whose chips hold part of cloud P at their own time."""
    T=np.arange(a0,a1,step); S=sky(P[:200],[obs(t) for t in T]); o=np.argsort(S[len(T)//2,0]); idx=o[(np.linspace(.03,.97,nq)*(len(o)-1)).astype(int)] if nq>1 else [0]; c={}; bad=0
    def g(a):
        try: return a[0],[z for l in layers for z in lst(a[1],a[2],l)]
        except Exception: return a[0],None
    with ThreadPoolExecutor(4) as ex:
        for t,L in ex.map(g,[(t,S[i,0,j],S[i,1,j]) for i,t in enumerate(T) for j in idx]):
            if L is None: bad+=1; continue
            for l in L:
                if abs(l['mjd']-t)<near*max(step,1.): c.setdefault(l['image'],l)
        ks=sorted(c); out=[]
        for k,q in zip(ks,sky(P[:200],[obs(c[k]['mjd']) for k in ks]) if ks else []):
            h=[next((z for z in (r[1] or []) if z['image']==k),None) for r in ex.map(g,[(0,q[0,j],q[1,j]) for j in idx])]; ch={z['chip']:z for z in h if z}
            if ch: out.append(dict(image=k,band=c[k]['band'],mjd=c[k]['mjd'],exp=c[k]['exp'],chips=list(ch.values()),share=sum(z is not None for z in h)/len(h)))
    print('queries',len(T)*len(idx)*len(layers),'failed',bad,'exposures near in time',len(c),'holding part of the cloud',len(out)); return out
