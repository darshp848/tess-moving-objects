"""Blind second measurement (own code) of one source in Mosaic3 64166 CCD2, plus DECam check of the same place."""
import json, warnings, numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.table import Table
from astropy.time import Time
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates
warnings.filterwarnings('ignore')
D='/tmp/w/m/'; T=(26.8256,29.1592); R=12
rng=np.random.default_rng(2)
G=Table.read(D+'cat/gaia_m16.csv'); P=Table.read(D+'cat/ps1_m16.csv')
col=lambda t,c: np.ma.filled(np.ma.asarray(t[c],dtype=float),np.nan)
def mof(p,x,y):   # unit-flux elliptical Moffat: a,b,c (inverse-width matrix), beta
    a,b,c,be=p; return (be-1)/np.pi*np.sqrt(max(a*b-c*c,1e-9))*(1+a*x*x+b*y*y+2*c*x*y)**-be
def fwhm(p): return 2*np.sqrt((2**(1/p[3])-1)/np.sqrt(p[0]*p[1]-p[2]**2))
class Im:
    def __init__(s,base):
        h=fits.open(base+'_image.fits'); s.d=h[1].data.astype(float); s.h=h[1].header; s.h0=h[0].header
        s.dq=fits.getdata(base+'_dq.fits',1); s.iv=fits.getdata(base+'_iv.fits',1).astype(float)
        s.R=max(R,int(np.ceil(2.5*float(s.h0.get('FWHM') or s.h.get('FWHM') or 0)))); s.w=WCS(s.h); s.scale=np.sqrt(abs(np.linalg.det(s.w.pixel_scale_matrix)))*3600
        s.t=Time(s.h0.get('MJD-OBS') or s.h['MJD-OBS'],format='mjd')+float(s.h0.get('EXPTIME') or s.h['EXPTIME'])/2/86400
    def cut(s,x,y,r=None,d=None):
        r=s.R if r is None else r
        d=s.d if d is None else d; i,j=int(round(x)),int(round(y))
        if min(i,j)<r+16 or i>=d.shape[1]-r-16 or j>=d.shape[0]-r-16: return None
        Y,X=np.mgrid[j-r:j+r+1,i-r:i+r+1]; sl=np.s_[j-r:j+r+1,i-r:i+r+1]
        return d[sl],s.iv[sl]*(s.dq[sl]==0),X,Y
    def build(s,x0,y0,rad=1000):
        pm=lambda c: np.nan_to_num(col(G,c)); dt=s.t.jyear-2016.
        s.gr=col(G,'ra')+pm('pmra')*dt/3.6e6/np.cos(np.radians(col(G,'dec'))); s.gd=col(G,'dec')+pm('pmdec')*dt/3.6e6
        gx,gy=s.w.all_world2pix(s.gr,s.gd,0,quiet=True); m=col(G,'phot_g_mean_mag')
        ok=(np.hypot(gx-x0,gy-y0)<rad)&(m>16)&(m<20.3)&(col(G,'ruwe')<1.4)
        st=[]
        for k in np.where(ok)[0]:
            o=np.hypot(gx-gx[k],gy-gy[k]); o[k]=99
            if (o<20).any(): continue
            c=s.cut(gx[k],gy[k]); 
            if c is None or (c[1]<=0).sum()>3: continue
            d,v,X,Y=c; W=np.sqrt(np.maximum(v,0)); b=np.median(np.r_[d[0],d[-1],d[:,0],d[:,-1]])
            f=lambda q: (W*(q[2]*mof(q[4:],X-q[0],Y-q[1])+q[3]-d)).ravel()
            try: r=least_squares(f,[gx[k],gy[k],(d-b).sum(),b,.1,.1,0,3],x_scale=[1,1,abs((d-b).sum())+1,.1,.1,.1,.1,1],bounds=([-9,-9,-np.inf,-np.inf,.001,.001,-1,1.5],[9e3,9e3,np.inf,np.inf,3,3,1,15]))
            except Exception: continue
            if r.x[2]*np.sqrt(np.median(v))>150 and np.hypot(r.x[0]-gx[k],r.x[1]-gy[k])<3: st.append((k,*r.x))
        s.st=np.array(st); fw=np.array([fwhm(q[5:]) for q in s.st]); g=abs(fw-np.median(fw))<.12*np.median(fw); s.st=s.st[g]
        # one shared shape: fit the median of normalised stars
        def f(p):
            out=[]
            for q in s.st:
                d,v,X,Y=s.cut(q[1],q[2]); M=mof(p,X-q[1],Y-q[2]); W=v>0
                A=np.c_[M[W],np.ones(W.sum())]; c=np.linalg.lstsq(A,d[W],rcond=None)[0]; out.append((d[W]-A@c)/q[3]/.002)
            return np.concatenate(out)
        s.p=least_squares(f,np.median(s.st[:,5:],0),loss='soft_l1',x_scale=[.1,.1,.1,1],bounds=([.001,.001,-1,1.5],[3,3,1,15])).x
        s.fw=fwhm(s.p); return s
    def forced(s,x,y,d=None,p=None):
        c=s.cut(x,y,d=d)
        if c is None: return np.nan,np.nan,np.nan,1
        D_,v,X,Y=c; M=mof(s.p if p is None else p,X-x,Y-y); v=np.maximum(v,0); W=np.sqrt(v).ravel()
        A=np.c_[M.ravel(),np.ones(M.size)]; C=np.linalg.pinv((A*W[:,None]).T@(A*W[:,None])); q=C@(A.T@(v*D_).ravel())
        core=np.hypot(X-x,Y-y)<s.fw; r=(D_.ravel()-A@q)*W; ch=(r[core.ravel()]**2).sum()
        return q[0],np.sqrt(C[0,0]),ch,int((v[core]<=0).sum())
    def fit(s,x,y,d=None,extra=False):
        c=s.cut(x,y,d=d); D_,v,X,Y=c; W=np.sqrt(np.maximum(v,0)); F0=s.forced(x,y,d)[0]; b=np.median(D_)
        def f(q):
            p=s.p.copy()
            if extra: p[:3]/=q[4]**2
            return (W*(q[2]*mof(p,X-q[0],Y-q[1])+q[3]-D_)).ravel()
        q0=[x,y,F0,b]+([1.] if extra else [])
        return least_squares(f,q0,x_scale=[1,1,abs(F0)+.1,.1]+([.2] if extra else [])).x
    def blanks(s,x,y,n=300,rmax=300):
        out=[]
        for _ in range(20000):
            a,b=x+rng.uniform(-rmax,rmax),y+rng.uniform(-rmax,rmax)
            if np.hypot(a-x,b-y)<15: continue
            c=s.cut(a,b)
            if c is None or (c[1]<=0).any(): continue
            sg=s.seg[int(round(b))-7:int(round(b))+8,int(round(a))-7:int(round(a))+8]
            if sg.any(): continue
            out.append((a,b,*s.forced(a,b)))
            if len(out)>=n: break
        return np.array(out)
    def mkseg(s):
        import sep; d=np.ascontiguousarray(s.d.copy()); k=(s.dq!=0)|(s.iv<=0); bg=sep.Background(d,mask=k)
        s.seg=sep.extract(d-bg.back(),2.5,err=bg.globalrms,mask=k,minarea=5,segmentation_map=True)[1]>0
    def zp(s,x0,y0,rad=1000):
        x,y=s.w.all_world2pix(col(P,'raMean'),col(P,'decMean'),0,quiet=True); g,r,z=[col(P,b+'MeanPSFMag') for b in 'grz']
        ok=(np.hypot(x-x0,y-y0)<rad)&(g-r>.4)&(g-r<1.2)&(z>16.5)&(z<19.5)&(g>0)&(r>0)&(abs(z-col(P,'zMeanKronMag'))<.12)&(col(P,'zMeanPSFMagErr')<.03)
        o=[]
        for k in np.where(ok)[0]:
            c=s.cut(x[k],y[k])
            if c is None or (c[1]<=0).sum()>3: continue
            try:q=s.fit(x[k],y[k])
            except Exception: continue
            if q[2]>0 and np.hypot(q[0]-x[k],q[1]-y[k])<2.5: o.append(z[k]+2.5*np.log10(q[2]))
        o=np.array(o); k=np.ones(len(o),bool)
        for _ in range(6): m=np.median(o[k]); sd=1.4826*np.median(abs(o[k]-m)); k=abs(o-m)<max(3*sd,.03)
        return np.median(o[k]),o[k].std(),int(k.sum())
s=Im(D+'img/mosaic-64166-CCD2'); hx,hy=[float(v) for v in s.w.all_world2pix(*T,0)]
s.build(hx,hy); s.mkseg()
best=max(((s.forced(hx+a,hy+b)[0],hx+a,hy+b) for a in np.arange(-10,10.1,.5) for b in np.arange(-10,10.1,.5)))
q=s.fit(best[1],best[2]); x,y,F=q[:3]
# plate: measured pixel -> header sky -> tangent offsets to Gaia, linear + quadratic correction
def resid(px,py): return (px-x)/1000,(py-y)/1000
def des(px,py,o): u,v=resid(px,py); c=[np.ones_like(u),u,v]+([u*u,u*v,v*v] if o==2 else []); return np.c_[tuple(c)]
k=s.st[:,0].astype(int); ra,de=s.w.all_pix2world(s.st[:,1],s.st[:,2],0); cd=np.cos(np.radians(T[1]))
dr=np.c_[(s.gr[k]-ra)*cd*3600,(s.gd[k]-de)*3600]
def plate(o):
    A=des(s.st[:,1],s.st[:,2],o); g=np.ones(len(A),bool)
    for _ in range(8):
        c=np.linalg.lstsq(A[g],dr[g],rcond=None)[0]; e=dr-A@c; sd=1.4826*np.median(abs(e[g]),0); g=(abs(e)<3.5*np.maximum(sd,.005)).all(1)
    sc=e[g].std(0,ddof=A.shape[1]); return c,sc,int(g.sum()),sc*np.sqrt(np.linalg.inv(A[g].T@A[g])[0,0])
c1,sc,nG,tie=plate(1); c2,sc2,nG2,tie2=plate(2)
r0,d0=s.w.all_pix2world(x,y,0); RA=float(r0+c1[0,0]/3600/cd); DE=float(d0+c1[0,1]/3600)
B=s.blanks(x,y); med=np.median(B[:,2]); sB=1.4826*np.median(abs(B[:,2]-med)); FF,eF,ch,nm=s.forced(x,y)
c=s.cut(x,y); ncore=int((np.hypot(c[2]-x,c[3]-y)<s.fw).sum())
def second(x,y,d=None):
    """two-star fit: grid of second places within 1.5 FWHM (and >0.5 FWHM); returns share, sep, dir, S/N by chi2 gain"""
    D_,v,X,Y=s.cut(x,y,d=d); W=np.sqrt(np.maximum(v,0)).ravel(); M1=mof(s.p,X-x,Y-y).ravel(); o=(0,0,0,0)
    st=.5
    for a in np.arange(-1.5*s.fw,1.5*s.fw+.1,st):
        for b in np.arange(-1.5*s.fw,1.5*s.fw+.1,st):
            h=np.hypot(a,b)
            if h>1.5*s.fw or h<.5*s.fw: continue
            A=np.c_[M1,mof(s.p,X-x-a,Y-y-b).ravel(),np.ones(M1.size)]*W[:,None]; C=np.linalg.pinv(A.T@A); z=C@(A.T@(W*D_.ravel())); sn=z[1]/np.sqrt(C[1,1])
            if sn>o[3]: o=(z[1]/(z[0]+z[1]),a,b,sn)
    return o
# planted copies: same flux at blank places, full free fit
off=[];fx=[];wd=[];sec=[];chs=[]
for a,b in B[:150,:2]:
    i,j=int(round(a)),int(round(b)); sl=np.s_[j-25:j+26,i-25:i+26]; keep=s.d[sl].copy()
    Y,X=np.mgrid[j-25:j+26,i-25:i+26]; s.d[sl]+=F*mof(s.p,X-a,Y-b)
    try:
        t=s.fit(a+rng.normal(0,.4),b+rng.normal(0,.4)); off.append((t[0]-a,t[1]-b)); fx.append(t[2]/F); chs.append(s.forced(t[0],t[1])[2])
        wd.append(abs(s.fit(t[0],t[1],extra=True)[4])); 
        if len(sec)<60: sec.append(second(t[0],t[1]))
    finally: s.d[sl]=keep
off=np.array(off); mad=lambda v: 1.4826*np.median(abs(v-np.median(v)),0)
r2=s.w.all_pix2world(x+off[:,0],y+off[:,1],0); cen=np.array([mad((r2[0]-r0)*cd*3600),mad((r2[1]-d0)*3600)])
err=np.sqrt(cen**2+tie**2+.02**2); w=abs(s.fit(x,y,extra=True)[4]); S2=second(x,y); sec=np.array(sec)
i,j=int(round(x)),int(round(y)); zp,zs,nz=s.zp(hx,hy); mag=zp-2.5*np.log10(F); chs=np.array(chs)
res=dict(expnum=64166,mid_utc=s.t.isot,x=x,y=y,ra=round(RA,7),dec=round(DE,7),err_ra_arcsec=err[0],err_dec_arcsec=err[1],centroid_err=cen.tolist(),planted_bias_pix=np.median(off,0).tolist(),
 tie_err=tie.tolist(),tie_scatter=sc.tolist(),n_gaia=nG,quad_minus_linear_arcsec=((c2-np.vstack([c1,np.zeros((3,2))]))[0]).tolist(),n_gaia_quad=nG2,
 offset_from_given_arcsec=[(RA-T[0])*cd*3600,(DE-T[1])*3600],psf_moffat=s.p.tolist(),flux=F,blank_scatter=sB,blank_median=med,n_blank=len(B),snr=(F-med)/sB,snr_ivar=F/eF,
 star_fwhm_arcsec=s.fw*s.scale,n_psf=len(s.st),width_ratio=w,width_planted_med_scatter=[float(np.median(wd)),float(mad(np.array(wd)))],
 chi2=ch,chi2_npix=ncore,chi2_planted_16_50_84=np.percentile(chs,[16,50,84]).tolist(),
 second=dict(share=S2[0],sep_arcsec=float(np.hypot(*S2[1:3])*s.scale),dx_dy_pix=[float(S2[1]),float(S2[2])],snr=S2[3],planted_share_50_84_95=np.percentile(sec[:,0],[50,84,95]).tolist(),planted_snr_50_84_95=np.percentile(sec[:,3],[50,84,95]).tolist(),fraction_planted_higher=float((sec[:,3]>=S2[3]).mean())),
 flagged_pix_in_core=nm,dq_core=np.unique(s.dq[j-4:j+5,i-4:i+5]).tolist(),dq_21x21_nonzero=int((s.dq[j-10:j+11,i-10:i+11]!=0).sum()),
 z_mag=mag,z_err=float(np.hypot(1.0857*sB/F,zs/np.sqrt(nz))),zp=zp,zp_scatter=zs,n_ps1=nz,planted_flux_ratio=float(np.median(fx)))
print('core\n',np.round((s.d[j-6:j+7,i-6:i+7]-np.median(c[0]))*np.sqrt(np.median(s.iv[j-9:j+10,i-9:i+10])),1))
gx,gy=s.w.all_world2pix(col(P,'raMean'),col(P,'decMean'),0,quiet=True); res['nearest_ps1_arcsec']=float(np.hypot(gx-x,gy-y).min()*s.scale)
dec=[]
for e in (783899,784262,790930):
    try:
        u=Im(D+f'img/decam-{e}-N16'); ux,uy=[float(v) for v in u.w.all_world2pix(RA,DE,0)]; u.build(ux,uy); u.mkseg(); b=u.blanks(ux,uy); sb=1.4826*np.median(abs(b[:,2]-np.median(b[:,2]))); z=u.zp(ux,uy)
        r=1/u.scale; g=[(u.forced(ux+a,uy+c)[0],a,c) for a in np.arange(-r,r+.01,.25) for c in np.arange(-r,r+.01,.25) if a*a+c*c<=r*r]; m=max(g)
        dec.append(dict(expnum=e,mid=u.t.isot,psf=u.p.tolist(),header_fwhm_pix=u.h0.get('FWHM') or u.h.get('FWHM'),x=ux,y=uy,n_psf=len(u.st),fwhm_arcsec=u.fw*u.scale,max_snr_1arcsec=m[0]/sb,at_place_snr=u.forced(ux,uy)[0]/sb,max_offset_arcsec=float(np.hypot(*m[1:])*u.scale),expected_snr=10**(-.4*(mag-z[0]))/sb,n_blank=len(b),zp=z,flagged_core=u.forced(ux,uy)[3]))
    except Exception as E: dec.append(dict(expnum=e,error=repr(E)))
res['decam']=dec
json.dump(res,open('/home/user/tess-moving-objects/link/work/code2_A11_k4m.json','w'),indent=1,default=float); print(json.dumps(res,default=float))
