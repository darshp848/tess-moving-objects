"""One CCD image: sky, matched filter S/N, peaks, forced values, Gaia tie. Mask code 7 (moving objects) is kept."""
from common import *; from astropy.io import fits; from astropy.wcs import WCS
from scipy.ndimage import median_filter,maximum_filter,zoom; from scipy.signal import fftconvolve; from scipy.spatial import cKDTree; from scipy.optimize import curve_fit
def gaia(n,t):
    G=np.array([[float(v) if v not in('','null') else np.nan for v in x.values()] for x in csv.DictReader(open(D+f'gaia_{n}.csv'))]); pm=np.nan_to_num(G[:,2:4]); y=(t-57388.)/365.25; c=np.cos(np.radians(G[:,1])); x=G[:,5]; g=G[:,4]
    r=g+.09837-.08592*x-.1907*x**2+.1701*x**3-.02263*x**4; i=g+.293-.6404*x+.09609*x**2+.002104*x**3; gg=g-.2199+.6365*x+.1548*x**2-.0064*x**3
    return dict(ra=G[:,0]+pm[:,0]*y/3.6e6/c,de=G[:,1]+pm[:,1]*y/3.6e6,G=g,col=x,r=r,i=i,g=gg,z=i-.55*(r-i))
class Im:
    def __init__(s,src,ra,de,t,gname,H=700,fwhm=None,band='r',zp=None):
        """src: Data Lab file stem in dec/ ('c4d_..._%s_25') or Legacy CCD name"""
        s.ra,s.de,s.t,s.band,s.name=ra,de,t,band,src
        if src.startswith('decam'):
            a,W=f.ccd_image(src,'ls-dr11',D+'ccd'); m=np.ones(a.shape,int); m[40:-40,40:-40]=0; w=np.ones(a.shape); hd={}
        else:
            o=lambda k: next(q for q in fits.open(D+'dec/'+src%k+'.fits') if q.data is not None and q.data.ndim==2); q=o('i'); a,hd=q.data,q.header; W=WCS(hd); m=o('d').data; w=o('w').data.astype(float)
        X,Y=[int(round(float(v))) for v in W.all_world2pix(ra,de,0)]; y0,x0=max(0,Y-H),max(0,X-H); sl=np.s_[y0:max(Y+H,1),x0:max(X+H,1)]; d=np.array(a[sl],float); m=m[sl]; w=np.array(w[sl],float); s.m=m; bad=((m>0)&(m!=7))|~np.isfinite(d)|(w<=0)|(d==0); s.bad=bad; s.hd=hd; s.W=W; s.x0,s.y0=x0,y0; s.w=np.where(bad,0,w)
        t_=np.where(bad,np.nan,d); med=np.nanmedian(t_); sd=1.48*np.nanmedian(abs(t_-med)); t_=np.where(abs(t_-med)>3*sd,np.nan,t_); n=32; ny,nx=-(-d.shape[0]//n),-(-d.shape[1]//n); g=np.array([[np.nanmedian(q) if np.isfinite(q:=t_[j*n:(j+1)*n,i*n:(i+1)*n]).sum()>100 else med for i in range(nx)] for j in range(ny)]); g=median_filter(g,3); b=zoom(np.pad(g,1,mode='edge'),n,order=1)[n:n+d.shape[0],n:n+d.shape[1]]; s.d=np.where(bad,0,d-b); s.sky=b
        yy,xx=np.indices(d.shape); r,e=W.all_pix2world(xx+x0,yy+y0,0); c=np.cos(np.radians(de)); s.c=c; s.E=(r-ra)*c*3600; s.N=(e-de)*3600; s.G=gaia(gname,t); s.off=(0.,0.); s.dm=0.; s.zp=zp or hd.get('MAGZERO',25.)
        s.sig=(fwhm or 4.)/2.355; s.kern(); s.run(); s.tie(); s.sig=s.width(); s.kern(); s.run(); s.tie()
    def kern(s): k=np.arange(-10,11); s.k=np.exp(-(k[:,None]**2+k**2)/2/s.sig**2); s.k/=s.k.sum()
    def run(s,add=None,keep=True):
        d=s.d if add is None else np.where(s.bad,0,s.d+add); a=fftconvolve(d*s.w,s.k,'same'); b=np.maximum(fftconvolve(s.w,s.k**2,'same'),1e-12*s.w.max()); good=b>.5*np.median(b[b>1e-3*b.max()]); q=a/np.sqrt(b)
        if add is None:                                     # local noise in 80 px boxes, from the filtered map itself: rises where stars crowd
            n=80; ny,nx=-(-d.shape[0]//n),-(-d.shape[1]//n); z=np.where(good,q,np.nan); al=1.48*np.nanmedian(abs(z-np.nanmedian(z))); g=np.array([[1.48*np.nanmedian(abs(v-np.nanmedian(v))) if np.isfinite(v:=z[j*n:(j+1)*n,i*n:(i+1)*n]).sum()>600 else al for i in range(nx)] for j in range(ny)]); s.n=np.maximum(zoom(np.pad(median_filter(g,3),1,mode='edge'),n,order=1)[n:n+d.shape[0],n:n+d.shape[1]],.8*al)
        sn=np.where(good,q/s.n,0); fl=np.where(good,a/b,0)
        if keep: s.sn,s.fl=sn,fl; s.err=np.where(good,s.n/np.sqrt(b),np.inf); s.good=good
        return sn,fl
    def mag(s,fl): return s.zp-2.5*np.log10(np.maximum(fl,1e-9))-s.dm
    def peaks(s,lim=5.,sn=None,fl=None,d=None,box=None):
        z=s.sn if sn is None else sn; fl=s.fl if fl is None else fl; d=s.d if d is None else d; j,i=np.where((z==maximum_filter(z,5))&(z>=lim)); g=(j>3)&(i>3)&(j<z.shape[0]-4)&(i<z.shape[1]-4); j,i=j[g],i[g]
        if box is not None: g=(abs(s.E[j,i]-box[0])<box[2])&(abs(s.N[j,i]-box[1])<box[3]); j,i=j[g],i[g]
        dy=.5*(z[j+1,i]-z[j-1,i])/np.maximum(2*z[j,i]-z[j+1,i]-z[j-1,i],1e-6); dx=.5*(z[j,i+1]-z[j,i-1])/np.maximum(2*z[j,i]-z[j,i+1]-z[j,i-1],1e-6); dx,dy=np.clip(dx,-1,1),np.clip(dy,-1,1); r,e=s.W.all_pix2world(i+dx+s.x0,j+dy+s.y0,0)
        a3=np.array([d[a-1:a+2,b-1:b+2].sum() for a,b in zip(j,i)]); f3=np.maximum(fl[j,i],1e-9)*s.k[9:12,9:12].sum(); return dict(E=(r-s.ra)*s.c*3600-s.off[0],N=(e-s.de)*3600-s.off[1],sn=z[j,i],mag=s.mag(fl[j,i]),sharp=a3/f3 if len(j) else a3,j=j,i=i,code=s.m[j,i])
    def xy(s,E,N): X,Y=s.W.all_world2pix(s.ra+(np.asarray(E)+s.off[0])/3600/s.c,s.de+(np.asarray(N)+s.off[1])/3600,0); return X-s.x0,Y-s.y0
    def at(s,E,N,r=.6,edge=3.):
        """Highest S/N within r arcsec; nan if a bad pixel or edge lies within edge arcsec."""
        out=[]; q=int(np.ceil(r/.262)); e=int(np.ceil(edge/.262))
        for X,Y in zip(*map(np.atleast_1d,s.xy(E,N))):
            i,j=int(round(float(X))),int(round(float(Y)))
            if not(e<=j<s.sn.shape[0]-e and e<=i<s.sn.shape[1]-e) or s.bad[j-e:j+e+1,i-e:i+e+1].any(): out.append(np.nan); continue
            yy,xx=np.mgrid[j-q:j+q+1,i-q:i+q+1]; out.append(float(s.sn[j-q:j+q+1,i-q:i+q+1][np.hypot(xx-X,yy-Y)*.262<=r+.13].max()))
        return np.array(out)
    def depth(s,E,N,r): k=np.hypot(s.E-E,s.N-N)<r; e=s.mag(5*s.err[k]); return np.percentile(e[np.isfinite(e)],[10,50,90]).round(2),round(float(s.bad[k].mean()),3)
    def tie(s):
        p=s.peaks(20.); g=s.G; T=cKDTree(np.c_[(g['ra']-s.ra)*s.c,g['de']-s.de]*3600); P=np.c_[p['E']+s.off[0],p['N']+s.off[1]]; d,k=T.query(P); u=(d<2.5)&(g['G'][k]>16.5)&(g['G'][k]<20.3)&np.isfinite(g['col'][k]); q=P[u]-T.data[k[u]]; m=np.median(q,0); v=np.hypot(*(q-m).T)<.4; m=np.median(q[v],0); s.off=tuple(m); s.sc=1.48*np.median(abs(q[v]-m),0); s.nst=int(v.sum()); dm=(s.zp-2.5*np.log10(s.fl[p['j'],p['i']]))[u][v]-g[s.band][k[u]][v]; s.dm=float(np.nanmedian(dm)); s.dms=float(1.48*np.nanmedian(abs(dm-s.dm))); s.st=np.c_[p['j'],p['i']][u][v]
    def width(s):
        o=[]
        for j,i in s.st[:200]:
            v=s.d[j-8:j+9,i-8:i+9]
            if v.shape!=(17,17) or s.bad[j-8:j+9,i-8:i+9].any(): continue
            yy,xx=np.mgrid[-8:9,-8:9]
            try: q,_=curve_fit(lambda X,A,x,y,w,b: (A*np.exp(-((X[0]-x)**2+(X[1]-y)**2)/2/w**2)+b).ravel(),(xx,yy),v.ravel(),p0=[v.max(),0,0,1.8,0]); o.append(abs(q[3]))
            except Exception: pass
        return float(np.median(o))
    def info(s): return f'{s.name} {s.band} stars {s.nst} offset to Gaia "{np.round(s.off,3)} scatter {np.round(s.sc,3)} zero point shift {s.dm:.2f} ({s.dms:.2f}) FWHM {s.sig*2.355*.262:.2f}" MJD mid {s.t:.5f}'
