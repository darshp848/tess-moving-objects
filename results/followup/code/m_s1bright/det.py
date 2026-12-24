"""One image, one predicted region: matched-filter S/N map, peaks, zero point from Legacy DR10 stars, width, other-night check, shifted regions."""
import json,requests,numpy as np,time,warnings; warnings.filterwarnings('ignore')
from scipy.ndimage import gaussian_filter,maximum_filter,median_filter
import smcut
def legacy(ra,de,h,layer='ls-dr10'):
    """Legacy Surveys DR10 catalogue within h deg: ra, dec, g, r, i, z, type."""
    c=np.cos(np.radians(de))
    for k in range(4):
        try:
            j=requests.get(f'https://www.legacysurvey.org/viewer/{layer}/1/cat.json',params=dict(ralo=ra-h/c,rahi=ra+h/c,declo=de-h,dechi=de+h),timeout=(10,90),headers={'User-Agent':'python-requests'}).json(); break
        except Exception as e: time.sleep(2+k); j=None
    return j
def flat(a):
    from scipy.ndimage import zoom
    bad=~np.isfinite(a); s=np.where(bad,np.nanmedian(a),a); b=16; H,W=[(v//b)*b for v in s.shape]; q=np.median(s[:H,:W].reshape(H//b,b,W//b,b),axis=(1,3)); q=median_filter(q,5); yy,xx=np.indices(s.shape); from scipy.ndimage import map_coordinates
    return s-map_coordinates(q,[(yy-7.5)/b,(xx-7.5)/b],order=1,mode='nearest')
def smap(a,w,fwhm_pix=None,s=None):
    bad=~np.isfinite(a); s=flat(a) if s is None else s
    sg=(fwhm_pix or 3.)/2.355; G=gaussian_filter(s,sg)*(4*np.pi*sg**2); q=G[~bad]; n=1.4826*np.median(abs(q-np.median(q))); return G/n,G,n,s
def peaks(sn,G,s,w,thr=5.):
    from scipy.ndimage import center_of_mass
    pk=(sn==maximum_filter(sn,5))&(sn>=thr); out=[]
    for y,x in zip(*np.where(pk)):
        if not(4<y<sn.shape[0]-5 and 4<x<sn.shape[1]-5): continue
        def ce(l,c,r): d=l-2*c+r; return .5*(l-r)/d if d else 0
        dy=ce(sn[y-1,x],sn[y,x],sn[y+1,x]); dx=ce(sn[y,x-1],sn[y,x],sn[y,x+1]); r,d=w.all_pix2world(x+dx,y+dy,0); b=s[y-4:y+5,x-4:x+5]; yy,xx=np.indices(b.shape)-4.; g=np.exp(-((xx-dx)**2+(yy-dy)**2)/8); f=(b*g).sum(); m=max((b*g*((xx-dx)**2+(yy-dy)**2)).sum()/f,0) if f>0 else 99
        out.append(dict(ra=float(r),dec=float(d),sn=float(sn[y,x]),flux=float(G[y,x]),m2=float(m),x=float(x+dx),y=float(y+dy)))
    return out
def off(ra,de,r0,d0): return ((np.asarray(ra)-r0+180)%360-180)*np.cos(np.radians(d0))*3600,(np.asarray(de)-d0)*3600
import os
def coadd(ra,de,size=600,ps=.5,layer='ls-dr10',bands='griz'):
    """Legacy Surveys coadd (nanomaggies per pixel) around a place."""
    from astropy.io import fits; from astropy.wcs import WCS
    f=smcut.C+f'ls_{ra:.4f}_{de:.4f}_{size}_{ps}.fits'
    if not os.path.exists(f):
        for k in range(4):
            r=requests.get('https://www.legacysurvey.org/viewer/fits-cutout',params=dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer=layer,pixscale=ps,bands=bands,size=size),timeout=(10,150),headers={'User-Agent':'python-requests'})
            if r.ok and r.content[:6]==b'SIMPLE': open(f,'wb').write(r.content); break
            time.sleep(3+k)
        else: raise RuntimeError(f'coadd {r.status_code}')
    h=fits.open(f)[0]; w=WCS(h.header).celestial; return h.data*(ps/.262)**2,w,h.header.get('BANDS')      # the viewer resamples without conserving flux
def stars(ra,de,band='i',**k):
    """Point-like coadd sources with magnitudes (aperture 2.5 arcsec radius)."""
    a,w,b=coadd(ra,de,**k); m=a[(b or 'griz').index(band)].astype(float); sn,G,n,s=smap(m,w,3.); P=peaks(sn,G,s,w,8.); yy,xx=np.indices(m.shape); out=[]
    for p in P:
        x,y=int(round(p['x'])),int(round(p['y'])); 
        if not(12<x<m.shape[1]-13 and 12<y<m.shape[0]-13): continue
        b_=m[y-12:y+13,x-12:x+13]; r=np.hypot(*(np.indices(b_.shape)-12.)); f=b_[r<=5].sum()-np.median(b_[(r>8)&(r<12)])*(r<=5).sum(); g=b_[r<=2.5].sum()-np.median(b_[(r>8)&(r<12)])*(r<=2.5).sum()
        if f>0: p.update(mag=22.5-2.5*np.log10(f),conc=g/f); out.append(p)
    return out
def calib(img,w,ra,de,band='i',lo=16.5,hi=20.,**k):
    """sn map etc., FWHM (pixels), zero point for the matched-filter flux, 5 sigma depth, median offsets of stars (arcsec)."""
    S=[s for s in stars(ra,de,band,**k) if lo<s['mag']<hi and s['conc']>.65]
    def match(P):
        o=[]
        for s in S:
            e,n=off([p['ra'] for p in P],[p['dec'] for p in P],s['ra'],s['dec']); d=np.hypot(e,n); j=d.argmin()
            iso=all((t is s) or t['mag']>s['mag']+2.5 or np.hypot(*off(t['ra'],t['dec'],s['ra'],s['dec']))>7 for t in S)
            if d[j]<2.5 and iso: o.append((s,P[j],float(e[j]),float(n[j])))
        return o
    best=None; s0=flat(img)
    for fw in np.arange(2.5,11,.5):
        sn,G,n,s=smap(img,w,fw,s0); P=peaks(sn,G,s,w,8.); 
        if not P: continue
        M=match(P); 
        if len(M)<3: continue
        q=np.median([p['sn']*10**(.4*(t['mag']-18)) for t,p,_,_ in M])
        if best is None or q>best[0]: best=(q,fw,M,n)
    q,fw,M,n=best; z=np.array([t['mag']+2.5*np.log10(p['flux']) for t,p,_,_ in M]); zp=np.median(z); return dict(fwhm=float(fw),zp=float(zp),zsd=float(1.48*np.median(abs(z-zp))),depth5=float(zp-2.5*np.log10(5*n)),nstar=len(M),dE=float(np.median([m[2] for m in M])),dN=float(np.median([m[3] for m in M])),sE=float(1.48*np.median(abs(np.array([m[2] for m in M])-np.median([m[2] for m in M])))),sN=float(1.48*np.median(abs(np.array([m[3] for m in M])-np.median([m[3] for m in M])))),m2=float(np.median([m[1]['m2'] for m in M])),m2sd=float(1.48*np.median(abs(np.array([m[1]['m2'] for m in M])-np.median([m[1]['m2'] for m in M])))))
