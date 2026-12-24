import numpy as np,glob,json,warnings; warnings.filterwarnings('ignore')
from scipy.ndimage import map_coordinates,shift as ndshift,zoom,median_filter,binary_dilation
from scipy.signal import fftconvolve
from scipy.spatial import cKDTree
H=520; PX=.2626; R0=15
def T(a,b,n=5): return np.stack([a**i*b**j for i in range(n) for j in range(n-i)],-1)
class Im:
    """one CCD cutout: sky-subtracted pixels, tie to the catalogue, star shape, flux scale"""
    def __init__(s,f,cat,k):
        z=np.load(f); s.f=f; s.raw=z['im'].astype(np.float32); s.P=z['P'].copy(); s.name=str(z['name']); s.ccd=str(z['ccd']); s.band=str(z['filt']).split()[0] if ' ' in str(z['filt']) else str(z['filt'])[0]
        s.ra0,s.de0=float(z['ra0']),float(z['de0']); s.mjd=float(z['mjd']); s.k=k; s.ok=False
        s.inv(); s.sky(); s.tie(cat)
    def inv(s):
        g=np.linspace(-H,H,25); X,Y=np.meshgrid(g,g); uv=s.fwd(X.ravel()+H,Y.ravel()+H); s.I=np.linalg.lstsq(T(uv[:,0]/137,uv[:,1]/137),np.stack([X.ravel()+H,Y.ravel()+H],1),rcond=None)[0]
    def fwd(s,x,y): return T((np.asarray(x)-H)/H,(np.asarray(y)-H)/H)@s.P
    def bwd(s,u,v): return T(np.asarray(u)/137,np.asarray(v)/137)@s.I
    def sky(s,raw=None):
        a=s.raw if raw is None else raw; n=64; m=a.shape[0]//n+1; G=np.full((m,m),np.nan)
        for i in range(m):
            for j in range(m):
                b=a[i*n:(i+1)*n,j*n:(j+1)*n]; b=b[np.isfinite(b)]
                if b.size<600: continue
                for _ in range(4):
                    md=np.median(b); sd=1.4826*np.median(abs(b-md)); b=b[abs(b-md)<2.5*sd+1e-9]
                G[i,j]=np.median(b)
        gd=np.isfinite(G)
        if gd.sum()<4: G[~gd]=0
        else:
            ij=np.argwhere(gd); t=cKDTree(ij); q=np.argwhere(~gd)
            if len(q): G[~gd]=G[gd][t.query(q)[1]]
            G=median_filter(G,3,mode='nearest')
        yy,xx=np.indices(a.shape); B=map_coordinates(G,[(yy-n/2)/n,(xx-n/2)/n],order=1,mode='nearest'); d=a-B
        f=np.isfinite(d); s.sig=1.4826*np.median(abs(d[f]-np.median(d[f]))); 
        if raw is None: s.d=d.astype(np.float32)
        return d.astype(np.float32)
    def tie(s,c):
        yr=2000+0.0; ref=np.where(c['ref_epoch']>2000,c['ref_epoch'],2016.); dt=(2000+(s.mjd-51544.5)/365.25)-ref; dt=np.where(c['pmra']!=0,dt,0)
        cd=np.cos(np.radians(s.de0)); ra=c['ra']+c['pmra']*dt/3.6e6/np.cos(np.radians(c['dec'])); de=c['dec']+c['pmdec']*dt/3.6e6
        u=(ra-s.ra0)*cd*3600; v=(de-s.de0)*3600; fl=c['flux_'+s.band].astype(float); s.cu,s.cv,s.cf=u,v,fl
        mag=22.5-2.5*np.log10(np.maximum(fl,1e-3)); g=(c['type']=='PSF')&(mag>16.3)&(mag<20.7)
        t=cKDTree(np.stack([u,v],1)); br=np.where(fl>0)[0]; idx=[]
        for i in np.where(g)[0]:
            nb=[j for j in t.query_ball_point([u[i],v[i]],6) if j!=i and fl[j]>.05*fl[i]]
            if not nb: idx.append(i)
        idx=np.array(idx); 
        for it in range(3):
            xy=s.bwd(u[idx],v[idx]); m=[]
            for i,(x,y) in zip(idx,xy):
                cx,cy=x,y; xi,yi=int(round(x)),int(round(y))
                if not(20<xi<2*H-20 and 20<yi<2*H-20): continue
                st=s.d[yi-12:yi+13,xi-12:xi+13]
                if not np.isfinite(st).all() or st.max()>30000: continue
                yy,xx=np.mgrid[yi-12:yi+13,xi-12:xi+13]
                for _ in range(12):
                    w=np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*2.2**2)); W=(w*st).sum()
                    if W<=0: break
                    dx=2*((w*st*xx).sum()/W-cx); dy=2*((w*st*yy).sum()/W-cy); cx+=np.clip(dx,-1,1); cy+=np.clip(dy,-1,1)
                    if abs(cx-x)>6 or abs(cy-y)>6: W=0; break
                if W<=0: continue
                sn=W/(s.sig*np.sqrt((w**2).sum()))
                if sn>20: m.append((i,cx,cy,sn))
            m=np.array(m)
            if len(m)<5: s.nstar=len(m); return
            i=m[:,0].astype(int); uv=s.fwd(m[:,1],m[:,2]); r=np.stack([u[i],v[i]],1)-uv; A=np.stack([np.ones(len(i)),(m[:,1]-H)/H,(m[:,2]-H)/H],1); A=A*np.array([1,1,1]) if len(i)>=12 else A*np.array([1,0,0]); gd=np.ones(len(i),bool)
            for _ in range(6):
                f=np.linalg.lstsq(A[gd],r[gd],rcond=None)[0]; e=r-A@f; sd=1.4826*np.median(abs(e[gd]),0)+.005; gd=(abs(e)<3.5*sd).all(1)
            # add shift+linear to polynomial: terms order a^i b^j, i outer, j inner
            s.P[0]+=f[0]; s.P[5]+=f[1]; s.P[1]+=f[2]; s.inv()
            if it==0: s.shift0=f[0].copy()
        s.nstar=int(gd.sum()); s.rms=(1.4826*np.median(abs(e[gd]),0)).round(4)
        m=m[gd]; S=[];F=[]
        for (ii,x,y,sn) in m:
            xi,yi=int(round(x)),int(round(y)); st=s.d[yi-R0-2:yi+R0+3,xi-R0-2:xi+R0+3]
            if st.shape!=(2*R0+5,2*R0+5) or not np.isfinite(st).all() or sn<40: continue
            q=ndshift(st,(yi-y,xi-x),order=3)[2:-2,2:-2]; yy,xx=np.indices(q.shape)-R0; ap=np.hypot(xx,yy)<9; F.append(q[ap].sum()); S.append(q/q[ap].sum())
        if len(S)<4: return
        yy,xx=np.indices((2*R0+1,2*R0+1))-R0; P=np.median(S,0); rr=np.hypot(xx,yy); P=np.where(rr<=R0-1,P,0); P=np.where(rr>8,np.maximum(P,0),P); s.psf=(P/P.sum()).astype(np.float32)
        hm=P.max()/2; s.fwhm=2*np.sqrt((P>hm).sum()/np.pi)*PX
        # flux scale: PSF-weighted flux against catalogue
        q=[];
        for (ii,x,y,sn) in m:
            xi,yi=int(round(x)),int(round(y)); st=s.d[yi-R0:yi+R0+1,xi-R0:xi+R0+1]
            if st.shape!=s.psf.shape or not np.isfinite(st).all(): continue
            p=ndshift(s.psf,(y-yi,x-xi),order=3); q.append(fl[int(ii)]/((p*st).sum()/(p*p).sum()))
        s.sc=float(np.median(q)); s.scerr=float(1.4826*np.median(abs(np.array(q)-s.sc))/s.sc); s.ok=True
    def crays(s,d):
        P=s.psf; c=R0; r=P[c,c]/np.mean([P[c+1,c],P[c-1,c],P[c,c+1],P[c,c-1]]); r2=P[c,c]/np.mean([P[c+1,c+1],P[c-1,c-1],P[c-1,c+1],P[c+1,c-1]])
        z=np.nan_to_num(d); n4=(np.roll(z,1,0)+np.roll(z,-1,0)+np.roll(z,1,1)+np.roll(z,-1,1))/4; n8=(np.roll(np.roll(z,1,0),1,1)+np.roll(np.roll(z,-1,0),1,1)+np.roll(np.roll(z,1,0),-1,1)+np.roll(np.roll(z,-1,0),-1,1))/4
        h=((z>1.25*r*np.maximum(n4,0)+6*s.sig)|(z>1.5*r2*np.maximum(n8,0)+6*s.sig)); return binary_dilation(h,iterations=1)|(z<-8*s.sig)
    def maps(s,d=None):
        """PSF-flux map, its error; aperture-flux map (5 arcsec diameter), its error; all in nanomaggies"""
        d=s.d if d is None else d; bad=~np.isfinite(d)|s.crays(d); w=(~bad).astype(np.float32); z=np.where(bad,0,d); P=s.psf; p2=float((P*P).sum()); K=P[::-1,::-1]
        num=fftconvolve(z,K,'same'); den=fftconvolve(w,K*K,'same'); ok=den>.75*p2; F=np.where(ok,num/np.maximum(den,1e-9),np.nan)*s.sc; E=np.where(ok,s.sig/np.sqrt(np.maximum(den,1e-9)),np.nan)*s.sc
        yy,xx=np.mgrid[-10:11,-10:11]; r=2.5/PX; D=np.clip(r+.5-np.hypot(xx,yy),0,1).astype(np.float32); A=D.sum(); n=fftconvolve(w,D,'same'); ok=n>.75*A; a=fftconvolve(z,D,'same'); B=np.where(ok,a/np.maximum(n,1e-9)*A,np.nan)*s.sc; Eb=np.where(ok,s.sig*np.sqrt(A*A/np.maximum(n,1e-9)),np.nan)*s.sc
        return [q.astype(np.float32) for q in(F,E,B,Eb)]
G=np.arange(-110,110.01,.25); UU,VV=np.meshgrid(G,G)
def samp(I,M,order=1):
    xy=I.bwd(UU.ravel(),VV.ravel()); f=np.isfinite(M); a=map_coordinates(np.where(f,M,0),[xy[:,1],xy[:,0]],order=order,cval=0); b=map_coordinates(f.astype(np.float32),[xy[:,1],xy[:,0]],order=1,cval=0)
    a[b<.99]=np.nan; return a.reshape(UU.shape).astype(np.float32)
def load(k):
    c=np.load(f'cat_{k}.npz'); c={q:c[q] for q in c.files}; c['type']=np.char.strip(c['type'].astype(str)); return c
def starmask(I):
    m=np.zeros(UU.shape,bool); mag=22.5-2.5*np.log10(np.maximum(I.cf,1e-3))
    for u,v,g in zip(I.cu,I.cv,mag):
        if g<19 and abs(u)<140 and abs(v)<140:
            r=min(3*10**(.12*(19-g)),40); 
            j0,j1=np.searchsorted(G,[u-r,u+r]); i0,i1=np.searchsorted(G,[v-r,v+r]); q=(UU[i0:i1,j0:j1]-u)**2+(VV[i0:i1,j0:j1]-v)**2<r*r; m[i0:i1,j0:j1]|=q
    return m
def nrm(S): 
    f=np.isfinite(S); md=np.median(S[f]); return 1.4826*np.median(abs(S[f]-md)),md
def snmaps(sci,Ft,Et,Bt,Ebt,sm,norm=None,ds=None):
    X=[None]*4
    for j,I in enumerate(sci):
        q=[samp(I,m) for m in I.maps(None if ds is None else ds[j])]
        X=[a if b is None else np.where(np.isfinite(b),b,a) for a,b in zip(q,X)]
    F,E,B,Eb=X; A=(F-Ft)/np.hypot(E,Et); A[(Ft/E>3.5)|sm]=np.nan; Q=(B-Bt)/np.hypot(Eb,Ebt); Q[(Bt/Eb>3.5)|sm]=np.nan
    if norm is None: a,_=nrm(A); b,_=nrm(Q); norm=(a,b)
    return A/norm[0],Q/norm[1],norm,X
