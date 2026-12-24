"""Code A. Gaussian-windowed centroid (own loop), own plate solution straight from pixels to the sky:
quadratic polynomial, stars within RAD pixels, 3-sigma clipping. Gaia DR3 moved with proper motion AND parallax."""
import sys,json,io,gzip,numpy as np,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time; from jplephem.spk import SPK
D='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/final/'; K=SPK.open('/home/user/tess_cache/known/de440s.bsp')
LIST=[('170316_070319','630796-N5'),('170329_051349','634867-N6'),('170329_051504','634868-N6'),('170522_013310','650116-S3'),('180214_080406','721226-S4'),('180314_062626','730194-S14'),('180314_062753','730195-S14'),('210220_090216','966793-N21'),('210601_010217','1003721-N18'),('210601_010557','1003722-S3'),('240401_041621','1285454-N21')]
V2={o['image'][4:]:o for o in json.load(open('/home/user/tess-moving-objects/results/followup/peak3_astrometry_v2.json'))['observations']}
def rd(f):
    b=open(f,'rb').read(); return fits.open(io.BytesIO(gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b))
def load(t):
    h=rd(D+f'img/im_{t}.fits'); im=np.array(h[-1].data,float); dq=np.array(rd(D+f'img/dq_{t}.fits')[-1].data); iv=np.array(rd(D+f'img/iv_{t}.fits')[-1].data,float); return im,dq,iv,h[0].header,h[-1].header
def gaia(k,mjd):
    G=json.load(open(D+f'dat/gaia_{k}.json')); f=lambda n:np.array([float(g[n]) if g[n] not in('','null') else np.nan for g in G]); g={n:f(n) for n in ('ra','dec','pmra','pmdec','parallax','ruwe','phot_g_mean_mag','bp_rp','ra_error','dec_error','pmra_error','pmdec_error')}
    jd=Time(mjd,format='mjd',scale='utc').tdb.jd; E=(K[0,3].compute(jd)+K[3,399].compute(jd))/149597870.7; dt=(jd-2457389.0)/365.25; a,d=np.radians(g['ra']),np.radians(g['dec']); px=np.nan_to_num(g['parallax'])
    dE=g['pmra']*dt+px*(E[0]*np.sin(a)-E[1]*np.cos(a)); dN=g['pmdec']*dt+px*(E[0]*np.cos(a)*np.sin(d)+E[1]*np.sin(a)*np.sin(d)-E[2]*np.cos(d))
    g['r']=g['ra']+dE/3.6e6/np.cos(d); g['d']=g['dec']+dN/3.6e6; g['e']=np.hypot(np.hypot(g['ra_error'],g['dec_error']),abs(dt)*np.hypot(g['pmra_error'],g['pmdec_error']))/1.414; return g
def tan(r,d,r0,d0):
    r,d,r0,d0=map(np.radians,(r,d,r0,d0)); c=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(r-r0); return np.degrees(np.cos(d)*np.sin(r-r0)/c)*3600,np.degrees((np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(r-r0))/c)*3600
def untan(x,e,r0,d0):
    x,e=np.radians(x/3600),np.radians(e/3600); r0,d0=np.radians(r0),np.radians(d0); q=np.cos(d0)-e*np.sin(d0); return np.degrees(r0+np.arctan2(x,q)),np.degrees(np.arctan2(np.sin(d0)+e*np.cos(d0),np.hypot(x,q)))
def wcen(im,ok,x,y,sig,n=30,maxmove=3.):
    """Gaussian-windowed centroid, sky from an annulus. Returns x,y,sky or None"""
    X,Y=int(round(x)),int(round(y)); h=int(np.ceil(12*sig/1.7)); 
    if X-h<0 or Y-h<0 or X+h>=im.shape[1] or Y+h>=im.shape[0]: 
        h=min(X,Y,im.shape[1]-1-X,im.shape[0]-1-Y)
        if h<4*sig: return None
    s=im[Y-h:Y+h+1,X-h:X+h+1]; g=ok[Y-h:Y+h+1,X-h:X+h+1]; yy,xx=np.mgrid[-h:h+1,-h:h+1]; r=np.hypot(xx,yy); a=s[g&(r>5*sig)]
    for _ in range(4): m=np.median(a); q=1.48*np.median(abs(a-m)); a=a[abs(a-m)<2.5*q]
    sky=np.median(a); s=np.where(g,s-sky,0); cx,cy=x-X,y-Y; x0,y0=cx,cy
    for _ in range(n):
        w=np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*sig**2)); t=(w*s).sum()
        if t<=0: return None
        ax,ay=2*(w*s*(xx-cx)).sum()/t,2*(w*s*(yy-cy)).sum()/t; cx+=ax; cy+=ay
        if np.hypot(cx-x0,cy-y0)>maxmove: return None
        if np.hypot(ax,ay)<1e-4: break
    return X+cx,Y+cy,sky
def apphot(im,x,y,sky,R):
    X,Y=int(round(x)),int(round(y)); h=int(R+2); Y0,X0=max(0,Y-h),max(0,X-h); s=im[Y0:Y+h+1,X0:X+h+1]; yy,xx=np.mgrid[Y0:Y0+s.shape[0],X0:X0+s.shape[1]]; w=np.clip(R+.5-np.hypot(xx-x,yy-y),0,1); return (w*(s-sky)).sum()
def poly(x,y,n):
    c=[np.ones_like(x),x,y]
    if n>1: c+=[x*x,x*y,y*y]
    if n>2: c+=[x**3,x*x*y,x*y*y,y**3]
    return np.stack(c,-1)
C0,DC=1.2,0.2   # BP-RP of a star with the object's g-r of about 0.95, and its doubt
def solve(k,t,deg=3,RAD=5000,GM=(16.,20.3),full=False,data=None,color=True):
    im,dq,iv,h0,h1=data or load(t); mid=h0['MJD-OBS']+h0['EXPTIME']/2/86400; o=V2[k]; r0,d0=o['ra_deg'],o['dec_deg']; w=WCS(h1); ok=(dq==0)&(iv>0); f=h1['FWHM']; sig=f/2.355
    x0,y0=map(float,w.all_world2pix(r0,d0,0)); T=wcen(im,ok|True if False else ok,x0,y0,sig); G=gaia(k,mid); gx,gy=w.all_world2pix(G['r'],G['d'],0,quiet=True)
    c=np.isfinite(G['pmra'])&np.isfinite(G['bp_rp'])&(G['ruwe']<1.4)&(G['phot_g_mean_mag']>GM[0])&(G['phot_g_mean_mag']<GM[1])&(gx>12)&(gx<2033)&(gy>12)&(gy<4081); S=[]
    noise=1/np.sqrt(np.median(iv[iv>0]))
    for j in np.where(c)[0]:
        q=np.hypot(gx-gx[j],gy-gy[j]); q[j]=99
        if (q<3.2*f).any(): continue
        X,Y=int(round(gx[j])),int(round(gy[j])); 
        if not ok[Y-3:Y+4,X-3:X+4].all(): continue
        m=wcen(im,ok,gx[j],gy[j],sig)
        if m is None: continue
        F=apphot(im,m[0],m[1],m[2],f); sn=F/(noise*np.sqrt(np.pi)*f)
        if sn<25: continue
        S.append((j,m[0],m[1],F,sn))
    S=np.array(S); j=S[:,0].astype(int); X,Y=S[:,1],S[:,2]; ex,ey=tan(G['r'][j],G['d'][j],r0,d0)
    s=np.hypot(sig*.263/S[:,4]*1.3,np.hypot(.012,G['e'][j]/1000)); near=np.hypot(X-T[0],Y-T[1])<RAD; g=near.copy(); col=G['bp_rp'][j]-C0; u=lambda x,y,q:np.c_[poly((x-T[0])/1000,(y-T[1])/1000,deg),q] if color else poly((x-T[0])/1000,(y-T[1])/1000,deg)
    for _ in range(8):
        A=u(X[g],Y[g],col[g])/s[g][:,None]; cx=np.linalg.lstsq(A,ex[g]/s[g],rcond=None)[0]; cy=np.linalg.lstsq(A,ey[g]/s[g],rcond=None)[0]; rx,ry=ex-u(X,Y,col)@cx,ey-u(X,Y,col)@cy
        sc=np.array([1.48*np.median(abs(v[g]/s[g])) for v in (rx,ry)]); n=near&(np.hypot(rx/s/sc[0],ry/s/sc[1])<3.5)
        if (n==g).all(): break
        g=n
    dof=g.sum()-A.shape[1]; c2=[((v[g]/s[g])**2).sum()/dof for v in (rx,ry)]; C=np.linalg.inv(A.T@A)[0,0]; tie=[np.sqrt(C*max(1,q)) for q in c2]
    E,N=cx[0],cy[0]; ra,de=untan(E,N,r0,d0); rms=[np.sqrt(np.average(v[g]**2)) for v in (rx,ry)]
    res=dict(code='A',ra=float(ra),dec=float(de),x=T[0],y=T[1],n_gaia=int(g.sum()),n_near=int(near.sum()),rms_E=float(rms[0]),rms_N=float(rms[1]),tie_E=float(tie[0]),tie_N=float(tie[1]),chi2red=[float(q) for q in c2],fwhm_px=f,mid=mid,color_E=float(cx[-1]) if color else 0.,color_N=float(cy[-1]) if color else 0.,mean_color=float(np.mean(col[g])+C0))
    if full: res['stars']=dict(j=j,X=X,Y=Y,rx=rx,ry=ry,s=s,g=g,G=G,F=S[:,3],sn=S[:,4]); res['cx']=cx; res['cy']=cy
    return res
if __name__=='__main__':
    out={}
    for k,t in LIST:
        dat=load(t); v=V2[k]; cd=np.cos(np.radians(v['dec_deg'])); a=[]
        for deg,R in ((3,5000),(2,2200),(1,1400)):
            try: r=solve(k,t,deg,R,data=dat)
            except Exception as e: print(k,deg,R,repr(e)[:90]); continue
            if (deg,R)==(3,5000): out[k]=r; print(k,t,'%.7f %.7f n=%d/%d rms %.3f %.3f tie %.3f %.3f chi2r %.2f %.2f'%(r['ra'],r['dec'],r['n_gaia'],r['n_near'],r['rms_E'],r['rms_N'],r['tie_E'],r['tie_N'],*r['chi2red']))
            if (deg,R)==(2,2200): out[k]['alt']=dict(ra=r['ra'],dec=r['dec'])
            print('    deg %d R %d n %d minus v2 E %+.3f N %+.3f tie %.3f colour E %+.3f N %+.3f per mag; mean colour %.2f'%(deg,R,r['n_gaia'],(r['ra']-v['ra_deg'])*cd*3600,(r['dec']-v['dec_deg'])*3600,r['tie_E'],r['color_E'],r['color_N'],r['mean_color']),flush=True)
    json.dump(out,open(D+'dat/A.json','w'),indent=1)
