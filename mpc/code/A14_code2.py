#!/usr/bin/env python3
"""A14, code 2 (blind). Empirical star shape (own oversampled ePSF, spline), free-position fit,
Gaia DR3 tie, planted copies. Input: mpc/inputs/A14_exposures.csv plus cached chips in WORK.
WORK holds m<id>.fits / p<id>.fits.fz (CFHT ccd35), b<expnum>_image/_dq.fits (BASS CCD3), g1.csv, g2.csv (Gaia DR3 TAP)."""
import numpy as np, sep, json, sys, os, warnings
from astropy.io import fits
from astropy.wcs import WCS
from astropy.table import Table
from astropy.time import Time
from astropy.coordinates import get_body_barycentric
from scipy.spatial import cKDTree
from scipy.interpolate import RectBivariateSpline
from scipy.ndimage import gaussian_filter
from scipy.optimize import least_squares
from multiprocessing import Pool
warnings.filterwarnings('ignore'); sep.set_extract_pixstack(5000000)
D='/tmp/w/A14_c2/'
MJD_REF=57388.5  # J2016.0 (TCB, minutes do not matter)
def gaia(f,mjd):
    G=Table.read(D+f); a=lambda k:np.array(np.ma.filled(np.ma.asarray(G[k],dtype=float),0.0))
    ra,de=a('ra'),a('dec'); dt=(mjd-MJD_REF)/365.25
    e=get_body_barycentric('earth',Time(mjd,format='mjd')).xyz.to_value('au')
    r,d=np.radians(ra),np.radians(de); plx=a('parallax')
    pe=np.array([-np.sin(r),np.cos(r),0*r]).T@e; pn=np.array([-np.sin(d)*np.cos(r),-np.sin(d)*np.sin(r),np.cos(d)]).T@e
    E=a('pmra')*dt-plx*pe; N=a('pmdec')*dt-plx*pn
    good=(np.ma.filled(np.ma.asarray(G['ruwe'],dtype=float),9)<1.4)&(a('pmra')!=0)
    return ra+E/3.6e6/np.cos(d),de+N/3.6e6,a('phot_g_mean_mag'),good
class PSF:
    """Oversampled empirical star, normalised to unit flux inside the fit box."""
    def __init__(s,grid,x): s.s=RectBivariateSpline(x,x,grid,kx=3,ky=3); s.x=x; s.m=x[-1]
    def __call__(s,dy,dx,w=1.0):
        u,v=dy/w,dx/w; o=s.s.ev(np.clip(u,-s.m,s.m),np.clip(v,-s.m,s.m))/w**2
        o[(abs(u)>s.m)|(abs(v)>s.m)]=0; return o
def pix(x,y,R,shape):
    x0,y0=int(round(x)),int(round(y)); r=int(np.ceil(R))
    if x0-r<0 or y0-r<0 or x0+r>=shape[1] or y0+r>=shape[0]: return None
    yy,xx=np.mgrid[y0-r:y0+r+1,x0-r:x0+r+1]; return yy.ravel(),xx.ravel()
def lin(d,v,M,a,b):
    A=np.stack([M,np.ones_like(M),a,b],1)/np.sqrt(v)[:,None]; c=np.linalg.lstsq(A,d/np.sqrt(v),rcond=None)[0]; return c
def fit(img,var,P,x,y,R,width=False,maxmove=4):
    """free x,y (and width), flux and sky solved linearly. returns x,y,flux,sky,w,resid info"""
    p=pix(x,y,R,img.shape)
    if p is None: return None
    yy,xx=p; k=((yy-y)**2+(xx-x)**2<=R*R)&np.isfinite(var[yy,xx]); yy,xx=yy[k],xx[k]
    if len(yy)<20: return None
    d,v=img[yy,xx],var[yy,xx]
    def f(q):
        M=P(yy-q[1],xx-q[0],q[2] if width else 1.0); c=lin(d,v,M,yy-y,xx-x); return (d-c[0]*M-c[1]-c[2]*(yy-y)-c[3]*(xx-x))/np.sqrt(v)
    b=([x-maxmove,y-maxmove]+([.3] if width else []),[x+maxmove,y+maxmove]+([3.] if width else []))
    try: s=least_squares(f,[x,y]+([1.] if width else []),bounds=b,x_scale=[.3,.3]+([.2] if width else []),diff_step=1e-3)
    except Exception: return None
    q=s.x; M=P(yy-q[1],xx-q[0],q[2] if width else 1.0); c=lin(d,v,M,yy-y,xx-x); r=s.fun
    return dict(x=q[0],y=q[1],w=q[2] if width else 1.,f=c[0],sky=c[1],chi=float(np.mean(r**2)),r=r,rr=np.hypot(yy-q[1],xx-q[0]))
def build(img,var,xy,half,os_=3,nit=4):
    x=np.arange(-half*os_,half*os_+1)/os_; n=len(x); xy=xy.copy(); P=None; sc=[]
    st=[]
    for a,b in xy:
        p=pix(a,b,half+1,img.shape)
        if p is None: continue
        yy,xx=p; d=img[yy,xx]; ok=np.isfinite(var[yy,xx])
        if ok.mean()<.97: continue
        st.append([a,b,yy[ok],xx[ok],d[ok]])
    for it in range(nit):
        U=[];V=[];Z=[]
        for s in st:
            a,b,yy,xx,d=s
            if P is None:
                r=np.hypot(yy-b,xx-a); sky=np.median(d[r>half*.85]); fl=(d-sky)[r<half*.85].sum()
            else:
                q=fit(img,var,P,a,b,half*.9)
                if q is None: s[0]=np.nan; continue
                s[0],s[1],sky,fl=q['x'],q['y'],q['sky'],q['f']; a,b=s[0],s[1]
            U.append(yy-b);V.append(xx-a);Z.append((d-sky)/fl)
        st=[s for s in st if np.isfinite(s[0])]
        U,V,Z=map(np.concatenate,(U,V,Z)); iu=np.rint(U*os_).astype(int)+half*os_; iv=np.rint(V*os_).astype(int)+half*os_
        base=P(U,V) if P is not None else np.zeros(len(U))
        res=Z-base; g=np.zeros((n,n)); num=np.zeros((n,n))
        k=(iu>=0)&(iu<n)&(iv>=0)&(iv<n); idx=iu[k]*n+iv[k]; o=np.argsort(idx); idx=idx[o]; rs=res[k][o]
        e=np.searchsorted(idx,np.arange(n*n+1))
        for c in range(n*n):
            if e[c+1]>e[c]: g.flat[c]=np.median(rs[e[c]:e[c+1]]); num.flat[c]=1
        sm=.9 if P is None else .7
        g=gaussian_filter(g*num,sm)/np.maximum(gaussian_filter(num,sm),1e-3)
        G=g+(P.s(x,x) if P is not None else 0)
        rad=np.hypot(*np.meshgrid(x,x)); G=G-np.median(G[(rad>half*.9)&(rad<half)]); G[rad>half]=0
        # centre by symmetric half-peak centroid, so that it does not wander
        c=np.clip(G-G.max()*.15,0,None); cy=(c.sum(1)*x).sum()/c.sum(); cx=(c.sum(0)*x).sum()/c.sum()
        sp=RectBivariateSpline(x,x,G); xs=np.clip(x+cy,-half,half); ys=np.clip(x+cx,-half,half); G=sp(xs,ys); G/=G.sum()/os_**2
        P=PSF(G,x)
    prof=[P(np.array([r*np.sin(t) for t in np.linspace(0,6.283,24)]),np.array([r*np.cos(t) for t in np.linspace(0,6.283,24)])).mean() for r in np.arange(0,half,.05)]
    return P,2*.05*np.argmax(np.array(prof)<prof[0]/2),len(st)
def design(u,o): return np.stack([u[:,0]**i*u[:,1]**j for i in range(o+1) for j in range(o+1-i)],1)
def tan(ra,de,r0,d0):
    r,d,r0,d0=map(np.radians,(ra,de,r0,d0)); c=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(r-r0)
    return np.degrees(np.stack([np.cos(d)*np.sin(r-r0)/c,(np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(r-r0))/c],-1))*3600
def untan(xi,eta,r0,d0):
    x,y=np.radians(xi/3600),np.radians(eta/3600); d0=np.radians(d0); de=np.cos(d0)-y*np.sin(d0)
    return r0+np.degrees(np.arctan2(x,de)),np.degrees(np.arctan2(np.sin(d0)+y*np.cos(d0),np.hypot(x,de)))
def coarse(S,g,c0,R):
    """find offset, rotation and scale of the header map from the star pattern alone"""
    C=[]
    for rot in np.arange(-.4,.41,.05):
        for sc in np.arange(.998,1.0101,.001):
            t=np.radians(rot); M=sc*np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]); Y=(g-c0)@M.T+c0
            Df=(S[:,None]-Y).reshape(-1,2); h,ex,ey=np.histogram2d(*Df.T,bins=80,range=[[-160,160]]*2)
            k=np.unravel_index(h.argmax(),h.shape)
            C.append((h.max(),rot,sc,Y+[ex[k[0]]+2,ey[k[1]]+2]))
    C.sort(key=lambda c:-c[0]); return [c[3] for c in C[:25]]
def load(kind,i):
    if kind=='C':
        f=D+f'm{i}.fits'; h=fits.open(f)[0] if os.path.exists(f) else fits.open(D+f'p{i}.fits.fz')['ccd35']
        d=np.ascontiguousarray(np.asarray(h.data,np.float32)); return d,(d<.3*np.nanmedian(d[d>0]))|~np.isfinite(d),WCS(h.header),h.header
    h=fits.open(D+f'b{i}_image.fits'); d=np.ascontiguousarray(np.asarray(h[1].data,np.float32)); q=np.asarray(fits.open(D+f'b{i}_dq.fits')[1].data)
    H=h[0].header; return d,(q!=0)|~np.isfinite(d),WCS(h[1].header),H
def run(a):
    kind,i,name,pl=a; rng=np.random.default_rng(int(i)); d,mask,w,H=load(kind,i)
    exp=float(H['EXPTIME']); mid=H['MJD-OBS']+exp/2/86400; dt=mid-pl['mjd']
    ra0=pl['ra']+dt*pl['re']/3600/np.cos(np.radians(pl['dec'])); de0=pl['dec']+dt*pl['rn']/3600
    scale=.185 if kind=='C' else .454; gain=float(H.get('GAIN',1.5)) if kind=='C' else None
    d=np.where(mask,0,d).astype(np.float32); bk=sep.Background(d,mask=mask,bw=32 if kind=='C' else 64,bh=32 if kind=='C' else 64); img=(d-bk.back()).astype(np.float64); sg=bk.rms().astype(np.float64)
    if gain is None: gain=float(np.median(bk.back()))/np.median(sg)**2 if np.median(bk.back())>10 else 1e9
    s,seg=sep.extract(img.astype(np.float32),1.5 if kind=='B' else 1.6,err=sg.astype(np.float32),mask=mask,minarea=5,segmentation_map=True)
    var=sg**2+np.clip(img,0,None)/gain; var[mask]=np.nan
    ra,de,G,good=gaia('g1.csv' if kind=='C' else 'g2.csv',mid)
    g=np.stack(w.all_world2pix(ra,de,0),1); ob=np.array(w.all_world2pix([ra0],[de0],0)).T
    c0=np.array([d.shape[1]/2,d.shape[0]/2]); S=np.stack([s['x'],s['y']],1)
    rnd=(s['a']/s['b']<1.5)&(s['npix']>9)&(s['peak']>12*np.median(sg)); sat=38000 if kind=='C' else 1e9
    if kind=='C':
        k=(G<20.8)&(abs(g-c0)<c0+350).all(1); gk=g[k]; sb=S[rnd][np.argsort(-s['flux'][rnd])][:350]
        T=cKDTree(sb); u=(gk-c0)/2000; bst=(0,)
        for p in coarse(sb,gk,c0,0):
            for o,r in((1,6),(1,4),(2,3),(2,2),(2,1.5),(2,1.5)):
                dd,j=T.query(p); m=dd<r
                if m.sum()<8: break
                c=np.linalg.lstsq(design(u[m],o),sb[j[m]],rcond=None)[0]; p=design(u,o)@c
            else:
                if m.sum()>bst[0]: bst=(m.sum(),c)
        nco,c=bst
        if nco<25: return dict(image=name,fail=f'star pattern not matched ({nco})')
        g=design((g-c0)/2000,2)@c; ob=design((ob-c0)/2000,2)@c
    ox,oy=ob[0]; T=cKDTree(S[rnd]); lim=(G<20.8) if kind=='C' else (G>15)&(G<19.5)
    near=(np.hypot(*(g-ob[0]).T)<1100) if kind=='B' else np.ones(len(G),bool)
    k=np.where(lim&good&near&(g>15).all(1)&(g<np.array(d.shape[::-1])-15).all(1))[0]
    dd,j=T.query(g[k]); m=dd<3; k=k[m]; sx=S[rnd][j[m]]; pk=s['cpeak'][rnd][j[m]]; TT=cKDTree(S)
    iso=np.array([len(TT.query_ball_point(q,4.5/scale*(.6 if kind=='B' else 1.)))==1 for q in sx])
    use=(pk<sat)&(iso if iso.sum()>25 else True); k,sx,pk=k[use],sx[use],pk[use]
    # star shape
    fw0=np.median(2.355*np.sqrt(s['a']*s['b'])[rnd]); half=int(np.ceil(max(2.6*fw0,8)))
    o=np.argsort(-pk)[:60]; P,fw,npsf=build(img,var,sx[o],half); R=1.6*fw
    F=[fit(img,var,P,*q,R,width=True) for q in sx]; ok=np.array([f is not None for f in F]); F=[f for f in F if f]; k=k[ok]
    W=np.array([f['w'] for f in F]); FL=np.array([f['f'] for f in F]); wmed=np.median(W); ws=1.4826*np.median(abs(W-wmed))
    XY=np.array([[f['x'],f['y']] for f in F]) ; F2=[fit(img,var,P,*q,R) for q in XY]; XY=np.array([[f['x'],f['y']] if f else [np.nan]*2 for f in F2])
    q=(abs(W-wmed)<max(5*ws,.12))&np.isfinite(XY[:,0]); k,XY,FL=k[q],XY[q],FL[q]
    # tie: chosen by leave-one-out scatter of the stars
    sky=tan(ra[k],de[k],ra0,de0); u=(XY-c0)/2000; uo=lambda x,y:(np.array([[x,y]])-c0)/2000
    sgm=np.sqrt((fw*scale/2.355*np.median(sg)*np.sqrt(4*np.pi)*fw/2.355/FL)**2+.012**2); wt=1/sgm; tie={}
    for od in(1,2,3):
        kk=np.ones(len(k),bool)
        for _ in range(6):
            A=design(u,od); c=np.linalg.lstsq(A[kk]*wt[kk,None],sky[kk]*wt[kk,None],rcond=None)[0]; r=(sky-A@c)
            rr=r*wt[:,None]; sd=1.4826*np.median(abs(rr[kk]),axis=0); kn=(abs(rr)<3.2*np.maximum(sd,.7)).all(1)
            if (kn==kk).all(): break
            kk=kn
        Aw=A[kk]*wt[kk,None]; C=np.linalg.inv(Aw.T@Aw); lev=np.einsum('ij,jk,ik->i',Aw,C,Aw); loo=r[kk]/(1-lev)[:,None]; wl=wt[kk,None]**2
        tie[od]=dict(c=c,C=C,k=kk,r=r[kk],loo=np.sqrt((loo**2*wl).sum(0)/wl.sum()),mad=1.4826*np.median(abs(loo),axis=0),chi=np.sqrt((rr[kk]**2).sum(0)/(kk.sum()-A.shape[1])))
    od=min(tie,key=lambda q:np.hypot(*tie[q]['loo'])*(1+.02*q)); t=tie[od]
    def place(x,y): e=(design(uo(x,y),od)@t['c'])[0]; return untan(*e,ra0,de0)
    te=np.sqrt((design(uo(ox,oy),od)@t['C']@design(uo(ox,oy),od).T)[0,0])*np.maximum(t['chi'],1)
    # exact pixel of the listed place through the final tie
    q=np.array([ox,oy])
    for _ in range(5):
        e=(design(uo(*q),od)@t['c'])[0]; J=np.array([(design(uo(*(q+v)),od)@t['c'])[0]-e for v in([1,0],[0,1])]).T; q=q-np.linalg.solve(J,e)
    ox,oy=q
    # blank places
    ys,xs=np.where(~mask); edge=(ys.min(),ys.max(),xs.min(),xs.max())
    base=dict(image=name,utc_mid=Time(mid,format='mjd').isot,mjd_mid=mid,pix_listed=[ox,oy],data_edges=[int(v) for v in edge],fwhm_arcsec=fw*scale,n_psf=npsf,order=od,
      loo={int(o_):[float(v) for v in tie[o_]['loo']] for o_ in tie},n_gaia=int(t['k'].sum()),band=str(H['FILTER'])[0] if kind=='C' else 'r')
    cut=img[max(0,int(oy)-30):int(oy)+31,max(0,int(ox)-30):int(ox)+31]; off=(ox-max(0,int(ox)-30),oy-max(0,int(oy)-30))
    def flux(x,y):
        p=pix(x,y,R,img.shape)
        if p is None: return None
        yy,xx=p; z=((yy-y)**2+(xx-x)**2<=R*R)&np.isfinite(var[yy,xx]); yy,xx=yy[z],xx[z]
        if len(yy)<.8*np.pi*R*R: return None
        return lin(img[yy,xx],sg[yy,xx]**2,P(yy-y,xx-x),yy-y,xx-x)[0]
    bad=seg>0; L=250 if kind=='C' else 300; B=[]; bl=[]
    for _ in range(20000):
        x,y=ox+rng.uniform(-L,L),oy+rng.uniform(-L,L); r=int(np.ceil(R))
        if x<edge[2]+R+1 or y<edge[0]+R+1 or x>edge[3]-R-1 or y>edge[1]-R-1 or np.hypot(x-ox,y-oy)<3*R: continue
        if bad[int(round(y))-r//2-1:int(round(y))+r//2+2,int(round(x))-r//2-1:int(round(x))+r//2+2].any() or mask[int(round(y))-r:int(round(y))+r+1,int(round(x))-r:int(round(x))+r+1].any(): continue
        f=flux(x,y)
        if f is not None: B.append(f); bl.append((x,y))
        if len(B)>=300: break
    B=np.array(B); nb=1.4826*np.median(abs(B-np.median(B))); nb=max(nb,B[abs(B-np.median(B))<5*nb].std())
    # significance map within 1.5 arcsec
    st=.5; rg=1.5/scale; gr=np.arange(-rg-1,rg+1.01,st); Z=np.array([[(flux(ox+a,oy+b) or -9e9)/nb for a in gr] for b in gr]); pkl=[]
    for a in range(1,len(gr)-1):
        for b in range(1,len(gr)-1):
            if Z[a,b]==Z[a-1:a+2,b-1:b+2].max() and Z[a,b]>3 and np.hypot(gr[a],gr[b])<=rg+.3: pkl.append((np.hypot(gr[a],gr[b])*scale,Z[a,b],gr[b],gr[a]))
    pkl.sort(); base['peaks_within_1.5']=[[round(float(v),2) for v in p] for p in pkl]
    base['edge_dist_px']=float(min(oy-edge[0],edge[1]-oy,ox-edge[2],edge[3]-ox)); cand=[p for p in pkl if p[1]>=5] or pkl
    if not cand: return dict(base,fail='no peak over S/N 3 within 1.5 arcsec; best '+str(round(float(Z.max()),1)),_c=cut,_o=off)
    c=cand[0]; f=fit(img,var,P,ox+c[2],oy+c[3],R); fwd=fit(img,var,P,ox+c[2],oy+c[3],R,width=True)
    if f is None: return dict(base,fail='fit failed (edge or masked pixels)',_c=cut,_o=off)
    base['edge_dist_px']=float(min(f['y']-edge[0],edge[1]-f['y'],f['x']-edge[2],edge[3]-f['x']))
    r=int(np.ceil(fw)); yy,xx=np.mgrid[int(f['y'])-r:int(f['y'])+r+2,int(f['x'])-r:int(f['x'])+r+2]; inn=np.hypot(yy-f['y'],xx-f['x'])<fw
    nm=int(mask[np.clip(yy[inn],0,d.shape[0]-1),np.clip(xx[inn],0,d.shape[1]-1)].sum()); cr=float(f['r'][f['rr']<fw].max())
    # planted copies, trailed by the listed motion, with Poisson noise of the source itself
    J=np.linalg.inv(J); tr=J@np.array([pl['re'],pl['rn']])*exp/86400; off5=np.linspace(-.4,.4,5); I=[];Wd=[];Fl=[]
    for x,y in bl[:250]:
        x+=rng.uniform(-.5,.5); y+=rng.uniform(-.5,.5); h=int(half)+1; X,Y=int(round(x)),int(round(y))
        if X-h<0 or Y-h<0 or X+h>=d.shape[1] or Y+h>=d.shape[0]: continue
        yy,xx=np.mgrid[Y-h:Y+h+1,X-h:X+h+1]; M=np.mean([P((yy-y-v*tr[1]).ravel(),(xx-x-v*tr[0]).ravel()) for v in off5],0).reshape(yy.shape)*f['f']
        M=M+rng.normal(size=M.shape)*np.sqrt(np.clip(M,0,None)/gain); sl=np.s_[Y-h:Y+h+1,X-h:X+h+1]
        im2=img[sl]+M; v2=sg[sl]**2+np.clip(im2,0,None)/gain; v2[mask[sl]]=np.nan; a_=x-(X-h)+rng.uniform(-.5,.5); b_=y-(Y-h)+rng.uniform(-.5,.5)
        q1=fit(im2,v2,P,a_,b_,R); q2=fit(im2,v2,P,a_,b_,R,width=True)
        if q1 and q2: I.append((q1['x']+X-h-x,q1['y']+Y-h-y)); Wd.append(q2['w']); Fl.append(q1['f'])
    I=np.array(I); Ji=np.linalg.inv(J); E=(I@Ji.T); dv=np.hypot(*(E-np.median(E,0)).T); g_=dv<6*np.median(dv);  # copies beyond 6 medians sit on unseen sources; counted as lost
    ce=E[g_].std(0); bias=E[g_].mean(0)
    A,Dc=place(f['x'],f['y'])
    return dict(base,ra_deg=float(A),dec_deg=float(Dc),centroid_ra=float(ce[0]),centroid_dec=float(ce[1]),tie_ra=float(te[0]),tie_dec=float(te[1]),sn=float(f['f']/nb),
      width_ratio=float(fwd['w']/wmed),width_range_planted=[float(v) for v in np.percentile(np.array(Wd)/wmed,[2.5,97.5])],gaia_rms_ra=float(t['r'][:,0].std()),gaia_rms_dec=float(t['r'][:,1].std()),
      off_listed=[float(v) for v in tan(np.array(A),np.array(Dc),ra0,de0)],n_planted=int(len(I)),n_planted_lost=int((~g_).sum()),planted_bias=[float(v) for v in bias],planted_flux_ratio=float(np.median(Fl)/f['f']),n_blank=len(B),
      masked_in_fwhm=nm,max_pixel_resid_sigma=cr,chi2=f['chi'],flux=float(f['f']),_c=cut,_o=off,pix=[f['x'],f['y']])
JOBS=[]
for l in Table.read('/home/user/tess-moving-objects/mpc/inputs/A14_exposures.csv',format='csv'):
    t0=Time(str(l['approx_utc'])).mjd; p=dict(mjd=t0,ra=float(l['ra_approx']),dec=float(l['dec_approx']))
    n=str(l['image'])
    if n.startswith('CFHT'): JOBS.append(('C',int(n.split()[-1]),n,dict(p,re=-85.,rn=-21.)))
    else: JOBS.append(('B',{'181212':84640022,'181213':84650074,'181214':84660056}[n[4:10]],n,dict(p,re=-172.,rn=41.)))  # rate from the three listed places
def safe(a):
    try: r=run(a)
    except Exception as e:
        import traceback; traceback.print_exc(); r=dict(image=a[2],fail='code error '+repr(e))
    v={k:(np.round(x,3).tolist() if isinstance(x,list) and k!='_c' and not isinstance(x[0] if x else 0,list) else x) for k,x in r.items() if k[0]!='_'}; print(json.dumps(v,default=float),flush=True); return r
if __name__=='__main__':
    sel=sys.argv[1:]; J=[j for j in JOBS if not sel or str(j[1]) in sel]
    with Pool(2) as p: R=p.map(safe,J,chunksize=1)
    import pickle; pickle.dump(R,open(D+'res%s.pkl'%('_'+sel[0] if sel else ''),'wb'))
    # ---- JSON (full runs only)
    if not sel:
        pos=[];no=[]
        for r in R:
            if 'ra_deg' not in r: no.append(dict(image=r['image'],reason=r['fail'])); continue
            need=max(10,3*r['fwhm_arcsec']/(.185 if r['image'].startswith('CFHT') else .454))
            if r['edge_dist_px']<need: no.append(dict(image=r['image'],reason=f"edge: source {r['edge_dist_px']:.1f} px from the end of the chip data, {need:.1f} needed (S/N {r['sn']:.1f} there, rough place {r['ra_deg']:.5f} {r['dec_deg']:.5f}, not to be used)")); continue
            n=f"plate model order {r['order']} by leave-one-out scatter; edge {r['edge_dist_px']:.0f} px; planted width range {r['width_range_planted'][0]:.2f}-{r['width_range_planted'][1]:.2f}; largest pixel above star shape {r['max_pixel_resid_sigma']:.1f} sigma; masked pixels in 1 FWHM {r['masked_in_fwhm']}; planted copies {r['n_planted']}, lost {r['n_planted_lost']}; floor of 0.020 arcsec not included"
            pos.append({**{k:r[k] for k in('image','utc_mid','ra_deg','dec_deg','centroid_ra','centroid_dec','tie_ra','tie_dec','sn','width_ratio','n_gaia','gaia_rms_ra','gaia_rms_dec')},'mag':None,'band':r['band'],'note':n,'fwhm_arcsec':r['fwhm_arcsec'],'loo_rms_by_order':r['loo'],'edge_dist_px':r['edge_dist_px'],'offset_from_listed_arcsec':r['off_listed'],'pix':r['pix']})
        json.dump(dict(object='A14',code='code 2, blind',positions=pos,not_measured=no),open('/home/user/tess-moving-objects/mpc/work/A14_code2.json','w'),indent=1,default=float)
