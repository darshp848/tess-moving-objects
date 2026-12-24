"""Own measurement of the Sector 2 track from pixels, and own orbit fit. Times at the spacecraft: BTJD - BARYCORR."""
import json,sys,numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.optimize import least_squares,curve_fit
from scipy.ndimage import map_coordinates
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2'); import eph
import os
D=os.environ.get('RDIR','/home/user/work-r/s2/'); Y0=int(os.environ.get('RY0',1300)); X0=int(os.environ.get('RX0',1200))+44
m=json.load(open(D+'meta_keep.json')); res=np.load(D+'res.npy'); sd=np.load(D+'sd.npy'); fs=np.load(D+'fs.npy')
print('blank frames dropped:',int((fs<0.05).sum())); fs[fs<0.05]=np.inf
btjd=np.array([(float(x['TSTART'])+float(x['TSTOP']))/2 for x in m]); bc=np.array([float(x['BARYCORR']) for x in m])
def mkwcs(c):
    h=fits.Header()
    for k,v in c.items():
        if k in('key','XTENSION','EXTNAME','CHECKSUM','INHERIT','SIMDATA','BACKAPP','DEADAPP','VIGNAPP') or k.endswith('P') and k[:5] in('CRPIX','CRVAL','CDELT','CTYPE','CUNIT','WCSNA','WCSAX'): continue
        try: h[k]=int(v)
        except ValueError:
            try: h[k]=float(v)
            except ValueError: h[k]=v
    h['NAXIS']=2; return WCS(h)
import warnings; warnings.filterwarnings('ignore')
W=[mkwcs(c) for c in m]
def setup(use_barycorr=True):
    global tsc,Rt,S
    tsc=2457000+btjd-(bc if use_barycorr else 0)      # JD TDB at the spacecraft
    S=eph.Sys(tsc.min()-60,tsc.max()+60)
    tess=eph.vectors('-95',tsc.min()-1,tsc.max()+1,'10m'); Rt=tess(tsc)[:,:3]
    return tess
tess=setup(True)
T0=2457000+1367.8186-0.0057          # reference observation time at the spacecraft
R0=tess(T0)[:3]
def state(p):
    ra,dec,d,ve,vq,vr=p; a,b=np.radians([ra,dec]); n=np.array([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)])
    e=np.array([-np.sin(a),np.cos(a),0]); q=np.cross(n,e)
    return np.r_[R0+d*n, ve*e+vq*q+vr*n], T0-d/eph.C
def path(p,idx=None,Robs=None,t=None):
    s,ep=state(p); t=tsc if t is None else t; Robs=Rt if Robs is None else Robs
    sol=S.prop(s,ep,(t.min()-0.2,t.max()+0.2)); ra,dec,dist=eph.observe(sol,t,Robs)
    return ra,dec,dist
def pix(ra,dec):
    return np.array([W[i].all_world2pix([[ra[i],dec[i]]],0,tolerance=1e-6)[0] for i in range(len(ra))])
good=sd<2.5*np.median(sd)
def stack(xy,sel,half=7):
    n=2*half+1; num=np.zeros((n,n)); den=np.zeros((n,n)); g=np.arange(-half,half+1.)
    for i in np.where(sel)[0]:
        x=xy[i,0]-X0; y=xy[i,1]-Y0
        if not(half+2<x<res.shape[2]-half-3 and half+2<y<res.shape[1]-half-3): continue
        yy,xx=np.meshgrid(y+g,x+g,indexing='ij')
        v=map_coordinates(res[i],[yy,xx],order=1); k=map_coordinates(good.astype(float),[yy,xx],order=1)>0.99
        k&=np.isfinite(v); v=np.where(k,v,0); w=k/fs[i]**2; num+=w*v; den+=w
    return num/np.maximum(den,1e-9), 1/np.sqrt(np.maximum(den,1e-9))
def gfit(img,err,half=7):
    g=np.arange(-half,half+1.); yy,xx=np.meshgrid(g,g,indexing='ij')
    f=lambda X,A,x0,y0,s: (A*np.exp(-((X[0]-x0)**2+(X[1]-y0)**2)/2/s**2))
    j=np.unravel_index(np.argmax(img[half-3:half+4,half-3:half+4]),(7,7)); p0=[img.max(),j[1]-3.,j[0]-3.,1.]
    try:
        p,c=curve_fit(f,(xx.ravel(),yy.ravel()),img.ravel(),p0,sigma=err.ravel(),absolute_sigma=True,bounds=([0,-5,-5,.5],[np.inf,5,5,2.5]))
    except Exception as e: return None
    # matched-filter S/N at fitted place
    k=np.exp(-((xx-p[1])**2+(yy-p[2])**2)/2/p[3]**2); sn=(k*img/err**2).sum()/np.sqrt((k*k/err**2).sum())
    return p,np.sqrt(np.diag(c)),sn
def segments(nseg=8):
    e=np.quantile(btjd,np.linspace(0,1,nseg+1)); return [(btjd>=e[i])&(btjd<=e[i+1]) for i in range(nseg)]
def measure(p,nseg=8,verbose=True):
    ra,dec,dist=path(p); xy=pix(ra,dec); out=[]
    img,err=stack(xy,np.ones(len(btjd),bool)); r=gfit(img,err)
    if verbose and r: print('  all: S/N %.1f  dx %.2f dy %.2f  sigma %.2f px'%(r[2],r[0][1],r[0][2],r[0][3]))
    for s in segments(nseg):
        img,err=stack(xy,s); r=gfit(img,err)
        if r is None: out.append(None); continue
        out.append((s,r[0][1],r[0][2],max(r[1][1],.03),max(r[1][2],.03),r[2]))
        if verbose: print('  seg t=%.2f n=%d S/N %.1f dx %.2f+-%.2f dy %.2f+-%.2f sig %.2f'%(btjd[s].mean(),s.sum(),r[2],r[0][1],r[1][1],r[0][2],r[1][2],r[0][3]))
    return xy,out,(ra,dec,dist)
def refit(p,xy,segs,free=(0,1,2,3,4,5),prior_vr=None):
    tgt=xy.copy(); wt=np.zeros(len(xy))
    for s in segs:
        if s is None: continue
        tgt[s[0]]+=[s[1],s[2]]; wt[s[0]]=1/np.hypot(s[3],s[4])/np.sqrt(s[0].sum())
    use=wt>0; sub=np.where(use)[0][::6]
    sc=np.array([1e-4,1e-4,.05,1e-5,1e-5,1e-4])
    def f(q):
        pp=np.array(p,float); pp[list(free)]+=q*sc[list(free)]
        ra,dec,_=path(pp,t=tsc[sub],Robs=Rt[sub]); x=np.array([W[i].all_world2pix([[a,b]],0,tolerance=1e-6)[0] for i,a,b in zip(sub,ra,dec)])
        r=((x-tgt[sub])*wt[sub,None]*np.sqrt(6)).ravel()
        if prior_vr is not None: r=np.r_[r,(pp[5]-prior_vr[0])/prior_vr[1]]
        return r
    o=least_squares(f,np.zeros(len(free)),x_scale=1.); pp=np.array(p,float); pp[list(free)]+=o.x*sc[list(free)]
    J=o.jac; cov=np.linalg.pinv(J.T@J); return pp,o.cost*2,np.sqrt(np.diag(cov))*sc[list(free)],cov
if __name__=='__main__':
    # start: the pipeline's reported straight track, d 6.38 au, zero radial speed
    tref=1367.8186; xr=1545.45+44+15.597*(btjd-tref); yr=1356.01-0.767*(btjd-tref)
    i0=np.argmin(abs(btjd-tref)); a0,d0=W[i0].all_pix2world([[1545.45+44,1356.01]],0)[0]; print('pipeline place at tref via full-frame WCS:',a0,d0)
    p=np.array([a0,d0,6.38,-0.004,0.0,0.0])
    A=np.c_[np.ones(len(btjd)),btjd-tref]; Ai=np.linalg.pinv(A); sub=np.arange(0,len(btjd),8)
    def f0(q):
        pp=p.copy(); pp[[0,1,3,4]]+=q*[1e-4,1e-4,1e-5,1e-5]; ra,dec,_=path(pp,t=tsc[sub],Robs=Rt[sub]); x=np.array([W[i].all_world2pix([[a,b]],0)[0] for i,a,b in zip(sub,ra,dec)])
        Asub=np.linalg.pinv(A[sub]); return np.r_[Asub@x[:,0]-[1545.45+44,15.597],Asub@x[:,1]-[1356.01,-0.767]]
    o=least_squares(f0,np.zeros(4)); p[[0,1,3,4]]+=o.x*[1e-4,1e-4,1e-5,1e-5]; print('start params',p,'resid',f0(o.x))
    for it in range(3):
        print('iteration',it); xy,segs,_=measure(p)
        p,chi2,err,cov=refit(p,xy,segs,free=(0,1,2,3,4),prior_vr=None)
        print(' fit: ra %.6f dec %.6f d %.3f+-%.3f ve %.6f vq %.6f vr %.5f chi2 %.1f'%(p[0],p[1],p[2],err[2],p[3],p[4],p[5],chi2))
    xy,segs,(ra,dec,dist)=measure(p)
    np.save(D+'p_fit.npy',p); json.dump(dict(p=list(p),T0=T0,err=list(err)),open(D+'p_fit.json','w'))
