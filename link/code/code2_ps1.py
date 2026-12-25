"""Blind second PSF measurement of a faint point source in five PS1 single warps (A14)."""
import json, time, numpy as np, sep
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import binary_dilation, map_coordinates, maximum_filter, median_filter
from scipy.optimize import least_squares, minimize
from scipy.signal import fftconvolve
from concurrent.futures import ProcessPoolExecutor
D='/tmp/w/warp/rings.v3.skycell.'
T=[('2019.020.wrp.r.56621_30487',49.5879,32.9394),('2019.020.wrp.r.56621_31634',49.5872,32.9393),
   ('2019.020.wrp.r.56625_33502',49.3637,32.9045),('2019.020.wrp.r.56625_34659',49.3631,32.9044),
   ('1940.025.wrp.i.56224_55109',45.2291,29.0310)]
H=10; G=np.arange(-H,H+1); YY,XX=np.mgrid[-H:H+1,-H:H+1]; R=6.0  # 1.5 arcsec
def psf(p,dx,dy,s=1.):
    a,b,t,be=p; c,n=np.cos(t),np.sin(t); u=(XX-dx)*c+(YY-dy)*n; v=-(XX-dx)*n+(YY-dy)*c
    return (be-1)/(np.pi*a*b*s*s)*(1+((u/a)**2+(v/b)**2)/s**2)**-be
def load(n):
    with fits.open(D+n+'.fits') as f:
        h=[x for x in f if x.header.get('NAXIS')==2][0]; hd=h.header.copy(); d=h.data.astype(float)
    w=WCS(naxis=2); w.wcs.ctype=['RA---TAN','DEC--TAN']; w.wcs.crval=[hd['CRVAL1'],hd['CRVAL2']]
    w.wcs.crpix=[hd['CRPIX1'],hd['CRPIX2']]; w.wcs.cdelt=[hd['CDELT1'],hd['CDELT2']]
    w.wcs.pc=[[hd.get('PC00%d00%d'%(i,j),float(i==j)) for j in(1,2)] for i in(1,2)]
    return d,hd,w
class Cut:
    def __init__(s,d,w,ra,de):
        s.w=w; x,y=w.all_world2pix(ra,de,0); s.x0=max(0,int(round(float(x)))-600); s.y0=max(0,int(round(float(y)))-600)
        c=d[s.y0:s.y0+1200,s.x0:s.x0+1200].copy(); s.m=np.isfinite(c); c[~s.m]=0
        b=sep.Background(c.copy(order='C'),mask=~s.m,bw=64,bh=64); s.c=(c-b.back())*s.m; s.rms=b.globalrms
        s.px,s.py=float(x)-s.x0,float(y)-s.y0
    def stars(s):
        o=sep.extract(s.c,8*s.rms,mask=~s.m,minarea=8); P=[]
        for q in o:
            x,y=int(round(q['x'])),int(round(q['y']))
            if q['flag'] or q['peak']>3e4 or q['b']/q['a']<.7 or min(x,y)<15 or max(x,y)>=min(s.c.shape)-15 or q['flux']<60*s.rms*8: continue
            st=s.c[y-H:y+H+1,x-H:x+H+1]
            if not s.m[y-H:y+H+1,x-H:x+H+1].all(): continue
            f=lambda v:(v[0]*psf((abs(v[3]),abs(v[4]),v[5],v[6]),v[1],v[2])-st).ravel()/np.sqrt(s.rms**2+np.clip(median_filter(st,3),0,None)).ravel()
            r=least_squares(f,[q['flux'],q['x']-x,q['y']-y,2.5,2.5,.3,2.5],bounds=([0,-3,-3,.3,.3,-4,1.3],[1e9,3,3,15,15,4,9]))
            v=r.x; res=st-v[0]*psf(v[3:7],v[1],v[2]); ap=sep.sum_circle(s.c,[x+v[1]],[y+v[2]],12.)[0][0]
            fw=2*np.sqrt(v[3]*v[4])*np.sqrt(2**(1/v[6])-1)
            # single-pixel events: one pixel holds a large share of the fitted flux
            P.append((*v,fw,ap/v[0],np.abs(res).max()/st.max(),x+v[1],y+v[2]))
        P=np.array(P); k=np.ones(len(P),bool)
        for _ in range(4):
            md=np.median(P[k,7]); sd=max(.05,1.48*np.median(abs(P[k,7]-md))); k=(abs(P[:,7]-md)<2.5*sd)&(P[:,9]<.25)&(P[:,7]>2.2)
        P=P[k]; s.P=P
        # common star shape: joint fit to the median of scaled, aligned star stamps
        Z=[]
        for v in P:
            Z.append(map_coordinates(s.c,[YY+v[11],XX+v[10]],order=3)/v[0])
        Z=np.median(Z,0); r=least_squares(lambda v:(v[0]*psf((v[1],v[2],v[3],v[4]),0,0)-Z).ravel(),[1,*np.median(P[:,3:5],0),.3,3],bounds=([.1,.3,.3,-4,1.3],[3,15,15,4,9]))
        s.p=r.x[1:5]; a=[]
        for v in P:
            x,y=int(round(v[10])),int(round(v[11])); q=psf(s.p,v[10]-x,v[11]-y); st=s.c[y-H:y+H+1,x-H:x+H+1]
            a.append(sep.sum_circle(s.c,[v[10]],[v[11]],12.)[0][0]/((q*st).sum()/(q*q).sum()))
        s.apc=float(np.median(a)); s.fwhm=float(2*np.sqrt(s.p[0]*s.p[1])*np.sqrt(2**(1/s.p[3])-1)*.25)
    def maps(s):
        s.M=[]
        for dx in(0,.5):
            for dy in(0,.5):
                q=psf(s.p,dx,dy)[::-1,::-1]; N=fftconvolve(s.c,q,'same'); W=fftconvolve(s.m*1.,q*q,'same'); F=(q*q).sum()
                ok=W>.7*F; s.M.append((dx,dy,np.where(ok,N/np.maximum(W,.1*F)*np.sqrt(np.clip(W/F,0,1)),0),ok))
        a,ok=s.M[0][2:]; g=ok.copy(); g[:45]=g[-45:]=0; g[:,:45]=g[:,-45:]=0
        sg=1.48*np.median(abs(a[g]-np.median(a[g]))); s.ok=g
        src=binary_dilation((a>6*sg)|(s.c>8*s.rms),iterations=10); near=binary_dilation(~s.m,iterations=3)
        s.blank=g&~src&~near; s.bright=binary_dilation((a>12*sg)&ok,iterations=16)
        r=np.random.default_rng(5); yy,xx=np.nonzero(s.blank); i=r.choice(len(xx),400,replace=False); s.bl=np.c_[xx[i],yy[i]]
        s.off=r.uniform(-.5,.5,(400,2)); f=[s.amp(s.c,x+a,y+b)[0] for (x,y),(a,b) in zip(s.bl,s.off)]
        s.sig=float(np.std(f)); s.mean=float(np.mean(f))
    def st(s,im,x,y):
        x,y=int(round(x)),int(round(y)); q=slice(y-H,y+H+1),slice(x-H,x+H+1); return im[q],s.m[q],x,y
    def amp(s,im,x,y,sc=1.,drop=None):
        d,m,i,j=s.st(im,x,y); m=m.copy()
        if drop: m[drop]=False
        q=psf(s.p,x-i,y-j,sc)*m; F=(q*q).sum(); return (q*d).sum()/F,(q*d).sum()**2/F
    def peak(s,im,x,y,rad):
        b=(-1e9,)
        for a in np.arange(-rad,rad+.1,.5):
            for c in np.arange(-rad,rad+.1,.5):
                if a*a+c*c<=rad*rad:
                    f,g=s.amp(im,x+a,y+c)
                    if f>0 and g>b[0]: b=(g,x+a,y+c)
        r=minimize(lambda v:-s.amp(im,*v)[1],b[1:],method='Nelder-Mead',options=dict(xatol=.003,fatol=1e-4,initial_simplex=[b[1:],(b[1]+.3,b[2]),(b[1],b[2]+.3)]))
        return (*r.x,s.amp(im,*r.x)[0])
    def width(s,im,x,y):
        g=np.arange(.2,3.01,.05); return float(g[np.argmax([s.amp(im,x,y,k)[1]*(s.amp(im,x,y,k)[0]>0) for k in g])])
    def snmax(s,rad):
        k=int(rad)+1; yy,xx=np.mgrid[-k:k+1,-k:k+1]; o=np.full(s.c.shape,-9.)
        for dx,dy,a,ok in s.M: o=np.maximum(o,maximum_filter(a/s.sig,footprint=(xx+dx)**2+(yy+dy)**2<=rad*rad))
        return o
    def full(s,x,y,rad):
        X,Y,f=s.peak(s.c,x,y,rad); d,m,i,j=s.st(s.c,X,Y); q=psf(s.p,X-i,Y-j); res=(d-f*q)*m
        core=(XX-(X-i))**2+(YY-(Y-j))**2<16; r2=np.where(core,res,-1e9); h=np.unravel_index(r2.argmax(),r2.shape); b=np.unravel_index(np.where(core&m,d,-1e9).argmax(),d.shape)
        f2=s.amp(s.c,X,Y,1.,b)[0]; ql=q*m; F=(ql*ql).sum(); ql[b]=0; F2=(ql*ql).sum()
        ra,de=s.w.all_pix2world(X+s.x0,Y+s.y0,0)
        return dict(ra=round(float(ra),7),dec=round(float(de),7),x_warp0=X+s.x0,y_warp0=Y+s.y0,flux=f,sn=f/s.sig,width=s.width(s.c,X,Y),
          largest_residual_sigma=float(res[h]/s.rms),brightest_pixel_sigma=float(d[b]/s.rms),sn_without_brightest_pixel=float(f2/(s.sig*np.sqrt(F/F2))),
          masked_pixels_in_4px=int((core&~m).sum()),offset_from_place_arcsec=float(np.hypot(X-x,Y-y)*.25)),X,Y
def run(k):
    n,ra,de=T[k]; d,hd,w=load(n); s=Cut(d,w,ra,de); s.stars(); s.maps(); r,X,Y=s.full(s.px,s.py,R)
    f=r['flux']; e=[];wd=[]; q=np.random.default_rng(9)
    for (x,y),(a,b) in list(zip(s.bl,s.off))[:100]:
        im=s.c[y-40:y+41,x-40:x+41].copy(); mm=s.m; yy,xx=np.mgrid[-40:41,-40:41]
        # plant on a small stamp, with source photon noise
        t=f*psf(s.p,a,b); im[40-H:40+H+1,40-H:40+H+1]+=t+q.normal(0,1,t.shape)*np.sqrt(np.clip(t,0,None)/float(hd.get('CELL.GAIN',1.)))
        s.m=mm[y-40:y+41,x-40:x+41]; u=s.peak(im,40+a+q.uniform(-1.5,1.5),40+b+q.uniform(-1.5,1.5),R); wd.append(s.width(im,u[0],u[1])); s.m=mm
        e.append((u[0]-40-a,u[1]-40-b,u[2]/f))
    e=np.array(e); g=np.hypot(e[:,0],e[:,1])<4
    rx,ry=[float(np.sqrt(np.mean(e[g,i]**2))*.25) for i in(0,1)]
    z=25+2.5*np.log10(hd['EXPTIME']); ft=f*s.apc
    r.update(err_x_arcsec=rx,err_y_arcsec=ry,planted=len(e),planted_wrong_peak=int((~g).sum()),planted_flux_ratio=float(e[g,2].mean()),planted_flux_scatter=float(e[g,2].std()),
      width_planted_16_50_84=np.percentile(np.array(wd)[g],[16,50,84]).tolist(),stars=len(s.P),star_fwhm_arcsec=s.fwhm,star_shape_moffat=s.p.tolist(),aperture_correction=s.apc,
      sigma_flux=s.sig,blank_places=400,blank_mean_flux=s.mean,pixel_rms=float(s.rms),zero_point=float(z),mag=float(z-2.5*np.log10(ft)),mag_err=float(1.0857*s.sig/f),
      mjd_obs=hd['MJD-OBS'],exptime=hd['EXPTIME'],mjd_mid_utc=hd['MJD-OBS']+hd['EXPTIME']/172800,sn_map=None)
    # chance test: random centers away from S/N>12 sources (1.5" + 4 px margin) and with few masked pixels
    o=s.snmax(R); c2=s.ok&~s.bright; yy,xx=np.nonzero(c2); i=np.random.default_rng(3).choice(len(xx),1000,replace=False); hits=[(x,y) for x,y in zip(xx[i],yy[i]) if o[y,x]>=5]
    c3=s.ok&~binary_dilation(s.bright,iterations=1); clean=0; fixed=0
    other={0:2,1:2,2:0,3:0}.get(k); on=T[other][0] if other is not None else '1940.025.wrp.i.56224_53737'
    d2,h2,w2=load(on); s2=Cut(d2,w2,ra,de); s2.stars(); s2.maps(); o2=s2.snmax(4)
    for x,y in hits:
        t,u,v=s.full(float(x),float(y),R)
        if t['sn_without_brightest_pixel']>=4 and t['width']>.6:
            clean+=1; a,b=int(round(u+s.x0-s2.x0)),int(round(v+s.y0-s2.y0)); fixed+=bool(o2[min(b,1199),min(a,1199)]>=3)
    r['chance']=dict(centers=1000,sn_ge_5=len(hits),sn_ge_target=int((o[yy[i],xx[i]]>=r['sn']).sum()),sn_ge_5_starlike=clean,of_those_also_sn3_in_other_image=int(fixed),other_image=on)
    r.pop('sn_map'); r['cross']={}
    for j in ([2,3] if k<2 else [0,1] if k<4 else []):
        d3,h3,w3=load(T[j][0]); c=Cut(d3,w3,r['ra'],r['dec']); c.stars(); c.maps(); t=c.full(c.px,c.py,4.)[0]
        r['cross'][T[j][0]]={a:t[a] for a in('sn','offset_from_place_arcsec','width','sn_without_brightest_pixel','masked_pixels_in_4px')}
    return n,r
if __name__=='__main__':
    t=time.time()
    with ProcessPoolExecutor(4) as p: out=dict(p.map(run,range(5)))
    json.dump(out,open('/home/user/tess-moving-objects/link/work/code2_A14_ps1.json','w'),indent=1,default=float)
    for n,r in out.items(): print(n,json.dumps({k:(round(v,7) if isinstance(v,float) else v) for k,v in r.items()},default=float))
    print(round(time.time()-t),'s')
