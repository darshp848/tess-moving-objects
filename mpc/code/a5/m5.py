"""Code 1 for A5. Star shape of the chip from its own bright stars, least-squares fit (x, y, flux, sky); star tie to Gaia DR3 at the date (header distortion kept,
robust linear correction over the chip, color term in BP-RP); copies of the object at empty places give the centroid error and the noise; Pan-STARRS DR2 gives the magnitude."""
import sys,json,csv,time,numpy as np,sep,warnings; warnings.filterwarnings('ignore'); P0='/home/user/tess-moving-objects/mpc/code'; sys.path[:0]=[P0,P0+'/a5']
import fetch as f, orbit5 as O
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
from scipy.ndimage import map_coordinates,spline_filter,gaussian_filter; from scipy.optimize import least_squares,minimize_scalar
S5=f.D+'../../a5/'; H=14; yy,xx=np.mgrid[-H:H+1,-H:H+1].astype(float); C0=0.90; PIX=.263
rob=lambda v:1.4826*np.nanmedian(abs(v-np.nanmedian(v)))
K=O.S; AUK=149597870.7
def num(v):
    try: return float(v)
    except Exception: return np.nan
def table(p): R=list(csv.DictReader(open(p))); return {k:np.array([num(r[k]) for r in R]) for k in R[0]}
class Frame:
    def __init__(s,a,dq,iv,h0,h1,x0=0,y0=0):
        s.h0,s.h1=h0,h1; s.dq=dq!=0; s.iv=np.where(s.dq,0,iv).astype('f8'); s.bad=s.iv<=0; a=np.ascontiguousarray(a.astype('f8')); b=sep.Background(a,mask=s.bad,bw=96,bh=96); s.a=a-b.back(); s.raw=a; s.ivm=np.median(s.iv[~s.bad]); s.w=WCS(h1); s.x0,s.y0=x0,y0; s.f=h1['FWHM']; s.sat=h1.get('SATURATE',45000); s.gain=np.mean([h1.get('GAINA',4.),h1.get('GAINB',4.)]); s.start=Time(h0['DATE-OBS'],scale='utc'); s.mid=s.start.mjd+h0['EXPTIME']/2/86400; s.t=h0['EXPTIME']
        s.M=None
    def pix(s,ra,de):
        x,y=s.w.all_world2pix(ra,de,0,quiet=True)
        if s.M is not None: x,y=[s.M[k,0]+s.M[k,1]*x+s.M[k,2]*y for k in(0,1)]
        return x-s.x0,y-s.y0
    def sky(s,x,y):
        x,y=np.asarray(x)+s.x0,np.asarray(y)+s.y0
        if s.M is not None: B=np.linalg.inv(s.M[:,1:]); u,v=x-s.M[0,0],y-s.M[1,0]; x,y=B[0,0]*u+B[0,1]*v,B[1,0]*u+B[1,1]*v
        return s.w.all_pix2world(x,y,0)
    def align(s,ra,de,reach=80):
        """raw chips only: find the rough offset to the Gaia places, then a linear map of the pixels (the fine tie follows as for all chips)"""
        from scipy.spatial import cKDTree
        G=gaia(s,ra,de); o=sep.extract(s.a,8.,err=1/np.sqrt(s.ivm),mask=s.bad,minarea=6); i=np.argsort(-o['flux'])[:900]; ox,oy=o['x'][i],o['y'][i]; g=(G['phot_g_mean_mag']<20)&(G['phot_g_mean_mag']>15); x,y=s.w.all_world2pix(G['r'][g],G['d'][g],0,quiet=True); k=(x>-100)&(x<2150)&(y>-100)&(y<4200); x,y=x[k],y[k]; dx=(ox[:,None]-x[None]).ravel(); dy=(oy[:,None]-y[None]).ravel(); h,a,b=np.histogram2d(dx,dy,bins=np.arange(-reach,reach+1,2)); j=np.unravel_index(np.argmax(gaussian_filter(h,1)),h.shape); M=np.array([[a[j[0]]+1,1,0],[b[j[1]]+1,0,1.]]); tr=cKDTree(np.c_[ox,oy])
        for r in(8,5,3,2):
            X=np.c_[np.ones(len(x)),x,y]; p=X@M.T; d,q=tr.query(p); u=d<r; M=np.stack([np.linalg.lstsq(X[u],z[q[u]],rcond=None)[0] for z in(ox,oy)])
        s.M=M; print('aligned: peak %d of %d, offset'%(h.max(),len(x)),M[0,0],M[1,0],'stars',u.sum(),'scatter px',np.std(d[u]),flush=True); return s
    def cut(s,x,y):
        X,Y=int(np.floor(x+.5)),int(np.floor(y+.5)); n=2*H+1; d=np.zeros((n,n)); v=np.zeros((n,n)); a0,b0=max(0,Y-H),max(0,X-H); z=s.a[a0:Y+H+1,b0:X+H+1]; q=np.s_[a0-Y+H:a0-Y+H+z.shape[0],b0-X+H:b0-X+H+z.shape[1]]; d[q]=z; v[q]=s.iv[a0:Y+H+1,b0:X+H+1]; return d,v,X,Y
def load(i): A=[fits.open(f.D+f'{i}_{k}.fits') for k in('image','dq','iv')]; return Frame(A[0][-1].data,A[1][-1].data,A[2][-1].data,A[0][0].header,A[0][-1].header)
class PSF:
    def __init__(s,m): s.m=m; s.c=spline_filter(m,order=3)
    def at(s,dx,dy,k=1.): return map_coordinates(s.c,[(yy-dy)/k+H,(xx-dx)/k+H],order=3,mode='constant',prefilter=False)/k**2
def fit(F,P,x,y,move=3.,k=1.,rad=None,fixed=False,d=None):
    d0,v,X,Y=F.cut(x,y); d=d0 if d is None else d; g=(np.hypot(xx-(x-X),yy-(y-Y))<(rad or 2.*F.f))&(v>0)
    if g.sum()<30: return None
    m=P.at(x-X,y-Y,k); f0=max((d*m)[g].sum()/(m[g]**2).sum(),1.); 
    for it in range(2):
        e=np.sqrt(1/np.where(v>0,v,1)+np.clip(m,0,None)*f0/F.gain+(.01*m*f0)**2)[g]
        if fixed:
            A=np.c_[m[g],np.ones(g.sum())]/e[:,None]; C=np.linalg.inv(A.T@A); c=C@(A.T@(d[g]/e)); return c[0],np.sqrt(C[0,0]),((d[g]/e-A@c)**2).sum()/(g.sum()-2)
        r=lambda p:((P.at(p[0],p[1],k)*p[2]*f0+p[3]/np.sqrt(F.ivm)-d)[g])/e
        q=least_squares(r,[x-X,y-Y,1.,0.],bounds=([x-X-move,y-Y-move,-20,-50],[x-X+move,y-Y+move,50,50]),x_scale=[.1,.1,.1,1]); m=P.at(q.x[0],q.x[1],k); f0=max(q.x[2]*f0,1.); 
        if it==0: pass
    C=np.linalg.pinv(q.jac.T@q.jac); return X+q.x[0],Y+q.x[1],f0,np.sqrt(C[2,2])*f0,np.sqrt(C[0,0]),np.sqrt(C[1,1]),2*q.cost/(g.sum()-4),q.x[3]
def width(F,P,x,y,d=None):
    """width of the source over the width of the stars: star shape stretched by k"""
    ks=np.arange(.4,2.61,.05); c=[]
    for k in ks:
        q=fit(F,P,x,y,1.5,k,d=d); c.append(q[6] if q else 9e9)
    # the minimum next to k=1: far above 2 the stretched shape only measures the sky
    i=int(np.argmin(abs(ks-1)))
    while 0<i<len(ks)-1 and min(c[i-1],c[i+1])<c[i]: i+=1 if c[i+1]<c[i-1] else -1
    if 0<i<len(ks)-1: a,b,e=c[i-1],c[i],c[i+1]; return float(ks[i]+.05*.5*(a-e)/(a-2*b+e))
    return float(ks[i])
def stars(F,lim=60):
    o=sep.extract(F.a,4.,err=1/np.sqrt(F.ivm),mask=F.bad,minarea=6); sn=o['flux']*np.sqrt(F.ivm)/(np.sqrt(np.pi)*F.f); r,_=sep.flux_radius(F.a,o['x'],o['y'],np.full(len(o),3*F.f),.5,normflux=o['flux']); return o,sn,r
def build(F,nmax=60):
    o,sn,r=stars(F); g=(sn>60)&(o['peak']<.6*F.sat)&(o['flag']==0)&np.isfinite(r); h=np.histogram(r[g],bins=np.arange(.3*F.f,1.2*F.f,.12)); k=np.argmax(np.convolve(h[0],[1,1,1],'same')); r0=h[1][k]+.06; r0=np.median(r[g&(abs(r-r0)<.3)]); st=g&(abs(r-r0)<.12*r0)&(sn>100); I=[]
    for i in np.where(st&(o['x']>H+2)&(o['x']<F.a.shape[1]-H-3)&(o['y']>H+2)&(o['y']<F.a.shape[0]-H-3))[0]:
        q=np.hypot(o['x']-o['x'][i],o['y']-o['y'][i]); q[i]=99
        if ((q<H+2)&(o['flux']>.01*o['flux'][i])).any(): continue
        if (F.cut(o['x'][i],o['y'][i])[1]<=0).any(): continue
        I.append(i)
    I=sorted(I,key=lambda i:-sn[i])[:nmax]; pos=[(o['x'][i],o['y'][i]) for i in I]; s=F.f/2.355; P=PSF(np.exp(-(xx**2+yy**2)/2/s**2)/2/np.pi/s**2); rr=np.hypot(xx,yy); W=np.exp(-(xx**2+yy**2)/2/s**2)
    for it in range(7):
        Z=[];n=[]
        for x,y in pos:
            q=fit(F,P,x,y)
            if q is None: continue
            d,v,X,Y=F.cut(q[0],q[1]); n.append(q[:2]); Z.append(map_coordinates((d-q[7]/np.sqrt(F.ivm))/q[2],[yy+q[1]-Y+H,xx+q[0]-X+H],order=3,mode='nearest'))
        Z=np.array(Z); m=np.median(Z,0); sg=1.48*np.median(abs(Z-m),0)+1e-7; w=abs(Z-m)<3*sg; m=(Z*w).sum(0)/np.maximum(w.sum(0),1); m-=np.median(m[rr>H-1]); m*=np.clip((H-rr)/2,0,1); cx,cy=(m*W*xx).sum()/(m*W).sum(),(m*W*yy).sum()/(m*W).sum(); m=map_coordinates(m,[yy+2*cy+H,xx+2*cx+H],order=3); P=PSF(m/m.sum()); pos=n
    P.n=len(pos); P.r0=r0; return P,o,sn,r
def gaia(F,ra,de):
    G=table(f.gaia(ra,de)); jd=F.start.tdb.jd+F.t/2/86400; E=(K[0,3].compute(jd)+K[3,399].compute(jd))/AUK; dt=(jd-2457389.)/365.25; a,d=np.radians(G['ra']),np.radians(G['dec']); px=np.nan_to_num(G['parallax']); dE=G['pmra']*dt+px*(E[0]*np.sin(a)-E[1]*np.cos(a)); dN=G['pmdec']*dt+px*(E[0]*np.cos(a)*np.sin(d)+E[1]*np.sin(a)*np.sin(d)-E[2]*np.cos(d)); G['r']=G['ra']+dE/3.6e6/np.cos(d); G['d']=G['dec']+dN/3.6e6; G['e']=np.hypot(np.hypot(G['ra_error'],G['dec_error']),abs(dt)*np.hypot(G['pmra_error'],G['pmdec_error']))/1414.; return G
def tierows(F,P,o,sn,r,G,faint=20.3):
    x,y=F.pix(G['r'],G['d']); ok=np.isfinite(G['pmra'])&np.isfinite(G['bp_rp'])&(G['ruwe']<1.4)&(G['phot_g_mean_mag']>16)&(G['phot_g_mean_mag']<faint)&(x>8)&(y>8)&(x<F.a.shape[1]-9)&(y<F.a.shape[0]-9); u=(sn>25)&(o['peak']<.65*F.sat); ox,oy=o['x'][u],o['y'][u]; R=[]
    from scipy.spatial import cKDTree; tr=cKDTree(np.c_[ox,oy]); ga=cKDTree(np.c_[np.nan_to_num(x,nan=-1e6),np.nan_to_num(y,nan=-1e6)])
    for i in np.where(ok)[0]:
        d,j=tr.query((x[i],y[i])); 
        if d>4 or len(ga.query_ball_point((x[i],y[i]),3*F.f))>1: continue
        X,Y=int(ox[j]+.5),int(oy[j]+.5)
        if F.bad[max(0,Y-3):Y+4,max(0,X-3):X+4].any(): continue
        q=fit(F,P,ox[j],oy[j],2.)
        if q is None or q[6]>8 or q[2]<=0: continue
        rr,dd=F.sky(q[0],q[1]); R.append(((G['r'][i]-rr)*np.cos(np.radians(dd))*3600,(G['d'][i]-dd)*3600,q[0],q[1],G['bp_rp'][i],np.hypot(np.hypot(q[4],q[5])/1.41*PIX,G['e'][i]),G['phot_g_mean_mag'][i]))
    return np.array(R)
def tie(R,x,y,near=1e9,deg=1,color=True):
    u=np.hypot(R[:,2]-x,R[:,3]-y)<near; Q=R[u]; X,Y=(Q[:,2]-x)/1000,(Q[:,3]-y)/1000; c=[np.ones(len(Q)),X,Y]+([X*X,X*Y,Y*Y] if deg>1 else [])+([Q[:,4]-C0] if color else []); A=np.stack(c,1); e=np.hypot(Q[:,5],.01); out=[]
    g=np.ones(len(Q),bool)
    for _ in range(12):
        B=A[g]/e[g][:,None]; C=np.linalg.inv(B.T@B); z=[C@(B.T@(Q[g,n]/e[g])) for n in(0,1)]; rs=np.stack([Q[:,n]-A@z[n] for n in(0,1)],1); sc=[max(1,rob(rs[g,n]/e[g])) for n in(0,1)]; g2=(abs(rs[:,0]/e/sc[0])<3.5)&(abs(rs[:,1]/e/sc[1])<3.5)
        if (g2==g).all(): break
        g=g2
    return dict(dE=z[0][0],dN=z[1][0],n=int(g.sum()),ntot=len(Q),rmsE=float(np.std(rs[g,0])),rmsN=float(np.std(rs[g,1])),eE=float(np.sqrt(C[0,0])*sc[0]),eN=float(np.sqrt(C[0,0])*sc[1]),cE=float(z[0][-1]) if color else 0,cN=float(z[1][-1]) if color else 0,ecol=float(np.sqrt(C[-1,-1])*max(sc)))
def seek(F,P,x,y,R=1.0):
    """highest star-shape S/N on a 0.5 px grid within R arcsec, then the free fit from there"""
    b=(-9,0,0); 
    h=max(4,int(np.ceil(R/PIX)))
    for dx in np.arange(-h,h+.1,.5):
        for dy in np.arange(-h,h+.1,.5):
            if np.hypot(dx,dy)*PIX<=R:
                q=fit(F,P,x+dx,y+dy,fixed=True)
                if q and q[0]/q[1]>b[0]: b=(q[0]/q[1],x+dx,y+dy)
    return b
def ps1zp(F,P,ra,de,band):
    T=table(f.ps1(ra,de)); T={k:np.where(v<-900,np.nan,v) for k,v in T.items()}; m,e=T[band+'MeanPSFMag'],T[band+'MeanPSFMagErr']; gr=T['gMeanPSFMag']-T['rMeanPSFMag']; x,y=F.pix(T['raMean'],T['decMean']); g=(m>16)&(m<20.5)&(e<.05)&(gr>.3)&(gr<1.2)&(abs(T['rMeanPSFMag']-T['rMeanKronMag'])<.08)&(x>18)&(y>18)&(x<F.a.shape[1]-19)&(y<F.a.shape[0]-19); Z=[]
    for i in np.where(g)[0]:
        d=np.hypot(x-x[i],y-y[i]); d[i]=99
        if d.min()<3*F.f: continue
        X,Y=int(x[i]),int(y[i])
        if F.bad[Y-4:Y+5,X-4:X+5].any() or F.raw[Y-4:Y+5,X-4:X+5].max()>.65*F.sat: continue
        q=fit(F,P,x[i],y[i],2.)
        if q and q[2]>25*q[3] and q[6]<6: Z.append((m[i]+2.5*np.log10(q[2]),gr[i]))
    Z=np.array(Z); u=np.ones(len(Z),bool)
    if len(Z)<4: return np.nan,np.nan,len(Z),0
    for _ in range(6): c=np.polyfit(Z[u,1]-.5,Z[u,0],1); r=Z[:,0]-np.polyval(c,Z[:,1]-.5); u=abs(r)<3*max(rob(r[u]),.01)
    return float(c[1]),float(rob(r[u])),int(u.sum()),float(c[0])
def empty(F,P,x,y,n=300,R=700,seed=1):
    """places without a source: forced fluxes there give the real noise; returns (positions, robust scatter / fit error)"""
    rng=np.random.default_rng(seed); sg=F.f/2.355; sm=gaussian_filter(np.where(F.bad,0,F.a),sg)*np.sqrt(4*np.pi)*sg*np.sqrt(F.ivm); P_=[];V=[];ny,nx=F.a.shape; t=0
    while len(P_)<n and t<9000:
        t+=1; a,b=x+rng.uniform(-R,R),y+rng.uniform(-R,R)
        if not(22<a<nx-23 and 22<b<ny-23) or np.hypot(a-x,b-y)<5*F.f: continue
        X,Y=int(a),int(b); 
        if F.bad[Y-4:Y+5,X-4:X+5].any(): continue
        r=np.s_[Y-14:Y+15,X-14:X+15]; ring=np.hypot(np.mgrid[-14:15,-14:15][0],np.mgrid[-14:15,-14:15][1])
        s=sm[r]
        if s.shape!=(29,29) or s[(ring>1.0*F.f)&(ring<2.6*F.f)].max()>5.5 or s[ring<=1.0*F.f].max()>4.5: continue   # looser in the centre than needed so the noise is not cut
        P_.append((a,b)); V.append(fit(F,P,a,b,fixed=True)[:2])
    V=np.array(V); return P_,float(rob(V[:,0]/V[:,1])),float(rob(V[:,0])),float(np.median(V[:,0]))
def inject(F,P,L,fl,seed=2):
    rng=np.random.default_rng(seed); R=[]
    for a,b in L:
        a,b=a+rng.uniform(-.5,.5),b+rng.uniform(-.5,.5); X,Y=int(np.floor(a+.5)),int(np.floor(b+.5)); d,v,_,_=F.cut(a,b); m=np.clip(P.at(a-X,b-Y),0,None)*fl; d=d+m+rng.normal(size=m.shape)*np.sqrt(m/F.gain); s=rng.normal(size=2)*.3
        Xs,Ys=int(np.floor(a+s[0]+.5)),int(np.floor(b+s[1]+.5))
        if (Xs,Ys)!=(X,Y): s*=0
        q=fit(F,P,a+s[0],b+s[1],3.,d=d)
        if q: R.append((q[0]-a,q[1]-b,q[2]/fl,q[6]))
    return np.array(R)
