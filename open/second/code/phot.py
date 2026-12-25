"""Own point-source fitting on one DECam chip. Second program, written blind."""
import numpy as np, sep, warnings, csv
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
from scipy.ndimage import map_coordinates, spline_filter, shift as ndshift
from scipy.optimize import least_squares
warnings.filterwarnings("ignore"); sep.set_extract_pixstack(2000000)
R=15            # half size of PSF stamp
def rd(f): return [ {k:(float(v) if v not in("","None") else np.nan) for k,v in r.items()} for r in csv.DictReader(open(f))]
class Chip:
    def __init__(s,W,exp,ccd,gaia,ps1,ra0,de0,rng):
        s.exp,s.ccd,s.rng=exp,ccd,rng
        h=fits.open(f"{W}/chips/{exp}-{ccd}-image.fits.gz"); p=h[0].header; e=h[1]; s.hdr=e.header
        s.im=e.data.astype("f4").copy(order="C"); s.im=s.im.byteswap().view(s.im.dtype.newbyteorder()) if s.im.dtype.byteorder==">" else s.im
        s.dq=fits.getdata(f"{W}/chips/{exp}-{ccd}-dq.fits.gz").astype("i4")
        g=lambda k:p.get(k,s.hdr.get(k))
        s.t=float(g("EXPTIME")); s.band=str(g("FILTER"))[0]; s.name=str(g("DATE-OBS"))
        s.mid=Time(g("DATE-OBS"),scale="utc").mjd+s.t/2/86400
        s.airmass=g("AIRMASS")
        s.bad=(s.dq!=0)|~np.isfinite(s.im); s.im[~np.isfinite(s.im)]=0
        b=sep.Background(s.im,mask=s.bad,bw=128,bh=128); s.im-=b.back().astype("f4"); s.rms=float(np.median(b.rms()[::50,::50]))
        s.wcs=WCS(s.hdr); s.ny,s.nx=s.im.shape
        s.src,s.seg=sep.extract(s.im,1.5,err=s.rms,mask=s.bad,minarea=6,segmentation_map=True,deblend_cont=0.005)
        s.x0,s.y0=[float(v) for v in s.wcs.all_world2pix(ra0,de0,0)]
        s.fwhm=None; s.gaia_tie(gaia); s.build(); s.tie(); s.zero(ps1)
    # ---- catalog places at the epoch
    def gaia_tie(s,g):
        yr=(s.mid-57388.5)/365.25   # J2016.0
        g=[r for r in g if np.isfinite(r["pmra"]) and r["ra_error"]<1]
        ra=np.array([r["ra"] for r in g]); de=np.array([r["dec"] for r in g])
        s.gra=ra+np.array([r["pmra"] for r in g])*yr/3.6e6/np.cos(np.radians(de)); s.gde=de+np.array([r["pmdec"] for r in g])*yr/3.6e6
        s.gm=np.array([r["phot_g_mean_mag"] for r in g]); s.ruwe=np.array([r["ruwe"] for r in g])
        x,y=s.wcs.all_world2pix(s.gra,s.gde,0,quiet=True); ok=(x>25)&(x<s.nx-25)&(y>25)&(y<s.ny-25)
        for k in("gra","gde","gm","ruwe"): setattr(s,k,getattr(s,k)[ok])
        x,y=x[ok],y[ok]
        dx=s.src["x"][None]-x[:,None]; dy=s.src["y"][None]-y[:,None]; d=np.hypot(dx,dy); j=d.argmin(1); m=d[np.arange(len(x)),j]<6
        ox,oy=np.median(dx[np.arange(len(x)),j][m]),np.median(dy[np.arange(len(x)),j][m]); s.off=(ox,oy)
        m=np.hypot(dx[np.arange(len(x)),j]-ox,dy[np.arange(len(x)),j]-oy)<2
        s.gx,s.gy=s.src["x"][j],s.src["y"][j]; s.gok=m; s.gflux=s.src["flux"][j]; s.gpeak=s.src["peak"][j]
        s.x0+=ox; s.y0+=oy
    def stamp(s,x,y,r=None):
        r=r or R
        i,j=int(round(x)),int(round(y))
        if i<r or j<r or i>=s.nx-r or j>=s.ny-r: return None
        return s.im[j-r:j+r+1,i-r:i+r+1],s.bad[j-r:j+r+1,i-r:i+r+1],i,j
    def build(s):
        near=np.hypot(s.gx-s.x0,s.gy-s.y0)
        good=s.gok&(s.ruwe<1.4)&(s.gm>16)&(s.gflux>60*s.rms*10)&(s.gflux<np.inf)
        L=[]
        srcx,srcy,srcf=s.src["x"],s.src["y"],s.src["flux"]
        for k in np.argsort(near):
            if not good[k]: continue
            st=s.stamp(s.gx[k],s.gy[k])
            if st is None or st[1].any(): continue
            d=np.hypot(srcx-s.gx[k],srcy-s.gy[k]); 
            if ((d>1.5)&(d<18)&(srcf>.01*s.gflux[k])).any(): continue
            L.append(k)
            if len(L)>=60: break
        s.pk=L; X=[(s.gx[k],s.gy[k]) for k in L]; psf=None
        for it in range(4):
            S=[]
            for q,(x,y) in enumerate(X):
                a,b,i,j=s.stamp(x,y); 
                if it: 
                    f=s.fit(x,y,rr=8); x,y=f["x"],f["y"]; X[q]=(x,y); st=s.stamp(x,y)
                    if st is None: continue
                    a,b,i,j=st
                c=ndshift(a.astype(float),(j-y,i-x),order=3,mode="nearest"); yy,xx=np.mgrid[-R:R+1,-R:R+1]; r=np.hypot(xx,yy)
                c=c-np.median(c[r>12]); S.append(c/c[r<9].sum())
            S=np.array(S); med=np.median(S,0); dev=np.array([np.abs(c-med).sum() for c in S]); keep=dev<np.median(dev)*2; P=S[keep]
            lo,hi=np.percentile(P,[15,85],axis=0); psf=np.ma.mean(np.ma.masked_outside(P,lo-1e-9,hi+1e-9) if 0 else np.sort(P,0)[int(.15*len(P)):max(int(.85*len(P)),1)],axis=0)
            taper=np.clip((R-r)/3,0,1); psf=psf*taper; psf/=psf.sum(); s.psf=psf; s.co=np.pad(psf,4); s.co=spline_filter(s.co,order=3)
        s.npsf=int(keep.sum()); s.fwhm=2*np.sqrt((psf>psf.max()/2).sum()/np.pi)
    def model(s,x,y,i,j,r,w=1.):
        yy,xx=np.mgrid[-r:r+1,-r:r+1]; return map_coordinates(s.co,[((yy+j-y)/w)+R+4,((xx+i-x)/w)+R+4],order=3,prefilter=False,mode="constant")/w**2
    def lin(s,a,m,ok):
        A=np.array([m[ok],np.ones(ok.sum())]).T; c,_,_,_=np.linalg.lstsq(A,a[ok],rcond=None); return c,a-c[0]*m-c[1]
    def fit(s,x,y,rr=None,im=None,free=True,w=1.):
        r=rr or int(np.ceil(1.6*s.fwhm)); st=s.stamp(x,y,r)
        if st is None: return None
        a,b,i,j=st; a=(a if im is None else im[j-r:j+r+1,i-r:i+r+1]).astype(float); yy,xx=np.mgrid[-r:r+1,-r:r+1]; ok=~b&(np.hypot(xx,yy)<=r+.5)
        if ok.sum()<20: return None
        def f(p): return s.lin(a,s.model(p[0],p[1],i,j,r,w),ok)[1][ok]/s.rms
        if free:
            q=least_squares(f,[x,y],x_scale=.3,diff_step=1e-3,max_nfev=25,bounds=([x-4,y-4],[x+4,y+4])); x,y=q.x
        c,res=s.lin(a,s.model(x,y,i,j,r,w),ok); return dict(x=float(x),y=float(y),f=float(c[0]),chi2=float((res[ok]**2).sum()/s.rms**2),n=int(ok.sum()),okfrac=float(ok.sum()/(np.hypot(xx,yy)<=r+.5).sum()))
    def width(s,x,y,im=None):
        W=np.arange(.4,2.2,.1); c=[s.fit(x,y,im=im,free=False,w=w)["chi2"] for w in W]; k=int(np.argmin(c))
        if 0<k<len(W)-1:
            a,b,d=c[k-1],c[k],c[k+1]; return float(W[k]+.05*(a-d)/(a-2*b+d))
        return float(W[k])
    # ---- own plate solution: residual of header solution against Gaia, quadratic in x,y, weight to nearby stars
    def tie(s):
        K=[k for k in range(len(s.gm)) if s.gok[k] and s.ruwe[k]<1.4 and 15.5<s.gm[k]<20.3 and s.gflux[k]>40*s.rms*s.fwhm]
        ox=[];
        for k in K:
            f=s.fit(s.gx[k],s.gy[k])
            if f is None or f["okfrac"]<1 : continue
            d=np.hypot(s.src["x"]-f["x"],s.src["y"]-f["y"])
            if ((d>3)&(d<2.2*s.fwhm)&(s.src["flux"]>.02*s.gflux[k])).any(): continue
            ox.append((k,f["x"],f["y"],f["f"]))
        k=np.array([o[0] for o in ox]); x,y,fl=[np.array([o[i] for o in ox]) for i in(1,2,3)]
        ra,de=s.wcs.all_pix2world(x,y,0); dr=(s.gra[k]-ra)*3600*np.cos(np.radians(de)); dd=(s.gde[k]-de)*3600
        d=lambda x,y:np.array([np.ones_like(x),(x-s.x0)/1000,(y-s.y0)/1000,((x-s.x0)/1000)**2,(x-s.x0)*(y-s.y0)/1e6,((y-s.y0)/1000)**2]).T
        sg=np.hypot(.010,s.fwhm*.263/2.35*s.rms*s.fwhm*1.5/fl); wt=1/sg*np.exp(-np.hypot(x-s.x0,y-s.y0)**2/2/1800**2)**.5
        m=np.ones(len(k),bool)
        for it in range(8):
            A=d(x,y); cr=np.linalg.lstsq(A[m]*wt[m,None],dr[m]*wt[m],rcond=None)[0]; cd=np.linalg.lstsq(A[m]*wt[m,None],dd[m]*wt[m],rcond=None)[0]
            rr,rd_=dr-A@cr,dd-A@cd; q=np.hypot(rr,rd_)/sg; m=q<4*np.median(q[m])
        s.cr,s.cd,s._d=cr,cd,d; s.ntie=int(m.sum()); br=m&(fl>np.median(fl[m])); s.tierms=(float(rr[br].std()),float(rd_[br].std()))
        s.tie_err=float(np.sqrt(np.linalg.inv((A[m]*wt[m,None]).T@(A[m]*wt[m,None]))[0,0])*max(1,np.sqrt(np.mean((rr[m]/sg[m])**2))))
        s.sx,s.sy,s.sf,s.sk=x,y,fl,k
    def sky(s,x,y):
        x,y=np.atleast_1d(np.float64(x)),np.atleast_1d(np.float64(y)); ra,de=s.wcs.all_pix2world(x,y,0); A=s._d(x,y); return ra+A@s.cr/3600/np.cos(np.radians(de)),de+A@s.cd/3600
    def pix(s,ra,de):
        x,y=[float(v) for v in s.wcs.all_world2pix(ra,de,0)]
        for _ in range(3):
            A=s._d(np.array([x]),np.array([y])); x,y=[float(v) for v in s.wcs.all_world2pix(ra-(A@s.cr)[0]/3600/np.cos(np.radians(de)),de-(A@s.cd)[0]/3600,0)]
        return x,y
    def zero(s,ps):
        s.zp=s.zperr=np.nan; s.nzp=0
        ps=[r for r in ps if r["gMeanPSFMag"]>0 and r["iMeanPSFMag"]>0 and .2<r["gMeanPSFMag"]-r["iMeanPSFMag"]<1.6 and abs(r["rMeanPSFMag"]-r["rMeanKronMag"])<.06 and r[s.band+"MeanPSFMag"]>0]
        if not ps: return
        ra=np.array([r["raMean"] for r in ps]); de=np.array([r["decMean"] for r in ps]); M=np.array([r[s.band+"MeanPSFMag"] for r in ps])
        sr,sd=s.sky(s.sx,s.sy); z=[]
        for i in range(len(sr)):
            q=np.hypot((ra-sr[i])*np.cos(np.radians(sd[i])),de-sd[i])*3600; j=q.argmin()
            if q[j]<.6 and s.sf[i]>0: z.append(M[j]+2.5*np.log10(s.sf[i]))
        z=np.array(z)
        if len(z)>4: med=np.median(z); mad=1.4826*np.median(abs(z-med)); z=z[abs(z-med)<3*mad+.01]; s.zp=float(np.median(z)); s.nzp=len(z); s.zperr=float(np.hypot(z.std()/np.sqrt(len(z)),.01)); s.zpscat=float(z.std())
    # ---- empty places round the object: pixels free of sources and flags
    def blanks(s,x,y,n=300,rmax=600):
        P=[];r=int(np.ceil(1.6*s.fwhm)); tries=0
        while len(P)<n and tries<40000:
            tries+=1; rad=rmax*(1+tries/10000); a,b=x+s.rng.uniform(-rad,rad),y+s.rng.uniform(-rad,rad)
            if np.hypot(a-x,b-y)<4*s.fwhm: continue
            st=s.stamp(a,b,r)
            if st is None or st[1].any(): continue
            i,j=st[2:]
            if (s.seg[j-r//2:j+r//2+1,i-r//2:i+r//2+1]>0).any(): continue   # source core free; wings of the wider box allowed
            P.append((a,b))
        return P
    def forced(s,P): return np.array([s.fit(a,b,free=False)["f"] for a,b in P])
def rob(v): return float(1.4826*np.median(abs(v-np.median(v))))
