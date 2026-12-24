"""One deep frame at a predicted place: Gaia tie, star width, matched filter, region test, shifted places. Used by c1.py and later rules."""
from lib import *
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter
def lsraw(ra,de,rad,layer,cache):
    """Legacy Surveys catalogue rows in a box (cached FITS)."""
    f=f'{cache}/ls_{ra:.4f}_{de:.4f}_{rad:.0f}_{layer}.fits'
    if not os.path.exists(f):
        c=rad/3600/np.cos(np.radians(de))
        for k in range(5):
            try: r=requests.get(f'https://www.legacysurvey.org/viewer/{layer}/cat.fits',params=dict(ralo=ra-c,rahi=ra+c,declo=de-rad/3600,dechi=de+rad/3600),timeout=(20,120),headers=UA); r.raise_for_status(); assert r.content[:6]==b'SIMPLE'; open(f,'wb').write(r.content); break
            except (requests.RequestException,AssertionError): time.sleep(3)
    return fits.open(f)[1].data
def lscat(ra,de,rad,layer='ls-dr9-north',cache=None):
    d=lsraw(ra,de,rad,layer,cache); m=lambda x: round(float(22.5-2.5*np.log10(max(x,1e-3))),2); return [dict(ra=float(r['ra']),dec=float(r['dec']),type=str(r['type']),g=m(r['flux_g']),r=m(r['flux_r']),z=m(r['flux_z'])) for r in d if str(r['type']).strip()!='DUP']
def gaia(ra,de,rad,cache,layer='ls-dr9-north'):
    """Reference stars: point sources of the Legacy Surveys (positions tied to Gaia), 15.5 < r < 20.7. VizieR did not answer on 24 Dec 2026."""
    d=lsraw(ra,de,rad*3600,layer,cache); r=22.5-2.5*np.log10(np.maximum(d['flux_r'],1e-3)); k=np.array([str(t).strip()=='PSF' for t in d['type']])&(r>15.5)&(r<20.7); n=k.sum(); o=np.zeros(n,dtype=[(q,'f8') for q in ('RA_ICRS','DE_ICRS','pmRA','pmDE','Gmag')]); o['RA_ICRS'],o['DE_ICRS'],o['Gmag']=d['ra'][k],d['dec'][k],r[k]; return o
def stars(A,w,G,mjd):
    yr=(mjd-57388.5)/365.25; c=np.cos(np.radians(G['DE_ICRS'])); gx,gy=w.all_world2pix(G['RA_ICRS']+G['pmRA']*yr/3.6e6/c,G['DE_ICRS']+G['pmDE']*yr/3.6e6,0); ny,nx=A.shape; k=np.where((gx>25)&(gx<nx-26)&(gy>25)&(gy<ny-26))[0]; o=[]
    for j in k:
        a,b=int(round(gx[j])),int(round(gy[j])); s=A[b-12:b+13,a-12:a+13].astype(float); q=A[b-20:b+21,a-20:a+21]; s=s-np.median(np.r_[s[0],s[-1],s[:,0],s[:,-1]]); nz=1.48*np.median(abs(q-np.median(q)))
        if not np.isfinite(s).all() or s.max()>40000 or s.max()<12*nz: continue
        yy,xx=np.mgrid[-12:13,-12:13]; cx=cy=0.
        for _ in range(20): g=np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*2.5**2))*s; t=g.sum(); cx,cy=cx+2*((g*(xx-cx)).sum()/t),cy+2*((g*(yy-cy)).sum()/t)
        if np.hypot(cx,cy)>8: continue
        # Gaussian width that maximises the matched S/N
        r2=(xx-cx)**2+(yy-cy)**2; sg=np.arange(1.,6,.1); v=[(s*np.exp(-r2/2/z**2)).sum()/z for z in sg]; o.append((a+cx-gx[j],b+cy-gy[j],sg[int(np.argmax(v))],G['Gmag'][j]))
    return np.array(o).reshape(-1,4)
def smap(A,w,sig):
    """Matched-filter S/N map with a local background, scaled by its own spread."""
    bad=~np.isfinite(A)|(A<=0); m=np.median(A[~bad]); d=np.where(bad,0,A-m); g=(~bad).astype(float); bg=gaussian_filter(d*(np.abs(d)<4*1.48*np.median(abs(d[~bad]))),25)/np.maximum(gaussian_filter(g*(np.abs(d)<4*1.48*np.median(abs(d[~bad]))),25),.05); d=np.where(bad,0,d-bg); F=gaussian_filter(d,sig)*4*np.pi*sig**2; ok=gaussian_filter(g,sig)>.98; s=1.48*np.median(abs(F[ok]-np.median(F[ok]))); return F/s,F,s,d,ok
def test(fn,place,cov,mjd,cache,rng_seed=13,nshift=50,lo=15,hi=60,flo=.3,layer='ls-dr9-north',log=print):
    """place: ra, dec at mid-exposure. cov: 2x2 arcsec^2 (E, N). Returns the strongest source in the 95% region and the counts at shifted places."""
    H=fits.open(fn); hd=H[0].header; G=gaia(*place,.07,cache,layer); C=lscat(*place,hi+20,layer,cache); cE,cN=[np.array(v) for v in off(np.array([q['ra'] for q in C]),np.array([q['dec'] for q in C]),*place)] if C else (np.zeros(0),np.zeros(0)); iv=np.linalg.inv(cov+np.eye(2)*flo**2)
    for x in H[1:]:
        A=x.data.astype(float); w=WCS(x.header); px,py=map(float,w.all_world2pix(*place,0))
        if not(10<px<A.shape[1]-10 and 10<py<A.shape[0]-10): continue
        st=stars(A,w,G,mjd); m=np.median(st[:,:2],0) if len(st)>3 else np.zeros(2); sd=1.48*np.median(abs(st[:,:2]-m),0) if len(st)>3 else [9,9]; sig=float(np.median(st[:,2])) if len(st)>3 else 2.; pix=float(np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix)))*3600); S,F,s,d,ok=smap(A,w,sig); r=int(hi*1.6/pix); y0,x0=max(0,int(py)-r),max(0,int(px)-r); sl=(slice(y0,min(A.shape[0],int(py)+r)),slice(x0,min(A.shape[1],int(px)+r))); yy,xx=np.mgrid[sl]; rr,dd=w.all_pix2world(xx-m[0],yy-m[1],0); E,N=off(rr,dd,*place); Q,O=S[sl],ok[sl]
        near=np.zeros(E.shape,bool)
        for a,b in zip(cE,cN): near|=(E-a)**2+(N-b)**2<1.5**2
        def best(o,free=True):
            a,b=E-o[0],N-o[1]; g=(iv[0,0]*a*a+2*iv[0,1]*a*b+iv[1,1]*b*b<5.99)&O; g=g&~near if free else g
            if not g.any(): return None
            v=np.where(g,Q,-99); k=np.unravel_index(v.argmax(),v.shape); return float(Q[k]),float(E[k]),float(N[k]),k,float(g.sum()*pix**2)
        b=best((0,0)); ba=best((0,0),False); rng=np.random.default_rng(rng_seed); c=[]
        while len(c)<nshift:
            o=rng.uniform(-hi,hi,2)
            if lo<np.hypot(*o)<hi: v=best(o); c.append(v[0] if v else -9)
        zp=hd.get('PHOT_C',np.nan)+(hd.get('PHOT_K') or 0)*((hd.get('AIRMASS') or 1)-1)+2.5*np.log10(hd['EXPTIME']); out=dict(chip=x.name,gaia_stars=len(st),tie_px=[round(float(v),2) for v in m],tie_scatter_px=[round(float(v),2) for v in sd],fwhm_arcsec=round(sig*2.355*pix,2),depth5=round(float(zp-2.5*np.log10(5*s)),2),shifted_ge5=int(sum(v>=5 for v in c)),shifted_max=round(max(c),1),shifted_median=round(float(np.median(c)),1),shifted_off_chip=sum(v==-9 for v in c))
        if ba: out['with_catalogue_places']=[round(v,2) for v in ba[:3]]
        if b:
            k=(b[3][0]+y0,b[3][1]+x0); sgs=np.arange(.8,5,.1)*1.; yy2,xx2=np.mgrid[-10:11,-10:11]; p=d[k[0]-10:k[0]+11,k[1]-10:k[1]+11]; wd=float(sgs[int(np.argmax([(p*np.exp(-(xx2**2+yy2**2)/2/z**2)).sum()/z for z in sgs]))]) if p.shape==(21,21) else np.nan
            ra,de=w.all_pix2world(k[1]-m[0],k[0]-m[1],0); dn=np.hypot(cE-b[1],cN-b[2]) if len(cE) else np.array([99.]); chi=np.array([b[1],b[2]])@iv@np.array([b[1],b[2]])
            out.update(sn=round(b[0],2),E=round(b[1],2),N=round(b[2],2),chi2=round(float(chi),2),ra=round(float(ra),6),dec=round(float(de),6),mag=round(float(zp-2.5*np.log10(max(F[k],1e-9))),2),width_ratio=round(wd/sig,2),nearest_catalogue_arcsec=round(float(dn.min()),1),region_sq_arcsec=round(b[4],1))
        return out,dict(img=d[sl],E=E,N=N,S=Q)
    return dict(note='place not on a chip'),None
def predicted(of,mjd,site,n=2000):
    x,c,ep=load(of); X=draw(x,c,n); r,d=sky(X,ep,[mjd],site,8.); e,k=off(r[0],d[0],r[0,0],d[0,0]); return (float(r[0,0]),float(d[0,0])),np.cov(e,k)
