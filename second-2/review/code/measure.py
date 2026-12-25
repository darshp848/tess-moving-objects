"""Blind review measurement: aperture photometry + windowed moment centroid. Own code of the reviewer.
usage: measure.py datadir list.json out.json"""
import sys,json,glob,os,warnings,csv
import numpy as np
from datetime import datetime,timedelta
from astropy.io import fits
from astropy.wcs import WCS
from scipy import ndimage as ndi
from scipy.optimize import least_squares
warnings.filterwarnings('ignore')
D,LF,OUT=sys.argv[1:4]
L={r['id']:r for r in json.load(open(LF))}
JOBS=[('M01','1320908-N18'),('M23','1320908-N18'),('M02','960161-S26'),('M31','960161-S26'),('M03','289885-N19'),('M04','414278-N14'),('M28','414278-N14'),('M07','420185-N1'),('M10','420185-N1'),('M24','420184-N1'),('M18','862902-N3'),('M11','286349-S5'),('M19','286349-S5'),('M06','193623-N20'),('M16','193623-N20'),('M09','cfht-789146'),('M14','cfht-789146'),('M15','cfht-789147'),('M33','cfht-789147')]
if len(sys.argv)>4: JOBS=[tuple(a.split(':')) for a in sys.argv[4:]]
rng=np.random.default_rng(20261225)
def rd(f):
    o=[]
    for r in csv.DictReader(open(f)):
        o.append({k:(float(v) if v not in('','null','None') else np.nan) for k,v in r.items()})
    return {k:np.array([x[k] for x in o]) for k in o[0]}
def ap(im,x,y,r,ri=None,ro=None):
    """aperture sum (5x5 subpixels) minus median of the annulus"""
    n=int(ro+3); xi,yi=int(round(x)),int(round(y))
    if xi-n<0 or yi-n<0 or xi+n>=im.shape[1] or yi+n>=im.shape[0]: return np.nan
    c=im[yi-n:yi+n+1,xi-n:xi+n+1]; Y,X=np.mgrid[-n:n+1,-n:n+1].astype(float); X-=x-xi; Y-=y-yi
    s=(np.arange(5)-2)/5; w=np.zeros_like(X)
    for a in s:
        for b in s: w+=np.hypot(X+a,Y+b)<=r
    w/=25; R=np.hypot(X,Y); return (w*(c-np.nanmedian(c[(R>=ri)&(R<=ro)]))).sum()
def cen(im,x,y,sig,ri,ro,it=40,maxmove=4):
    """Gaussian-window first moment, iterated"""
    x0,y0=x,y; n=int(ro+3)
    for _ in range(it):
        xi,yi=int(round(x)),int(round(y))
        if xi-n<0 or yi-n<0 or xi+n>=im.shape[1] or yi+n>=im.shape[0]: return np.nan,np.nan
        c=im[yi-n:yi+n+1,xi-n:xi+n+1]; Y,X=np.mgrid[yi-n:yi+n+1,xi-n:xi+n+1]; R=np.hypot(X-x,Y-y)
        s=c-np.nanmedian(c[(R>=ri)&(R<=ro)]); w=np.exp(-R**2/2/sig**2)*(R<4*sig); q=(w*s).sum()
        if not q>0: return np.nan,np.nan
        dx=2*(w*s*(X-x)).sum()/q; dy=2*(w*s*(Y-y)).sum()/q; x+=dx; y+=dy
        if np.hypot(x-x0,y-y0)>maxmove: return np.nan,np.nan
        if abs(dx)+abs(dy)<2e-4: break
    return x,y
def gfit(im,x,y,f):
    """round Gaussian least squares: fwhm only"""
    n=int(2*f)+1; xi,yi=int(round(x)),int(round(y)); c=im[yi-n:yi+n+1,xi-n:xi+n+1]
    if c.shape!=(2*n+1,2*n+1): return np.nan
    Y,X=np.mgrid[yi-n:yi+n+1,xi-n:xi+n+1]
    r=least_squares(lambda p:(p[0]*np.exp(-((X-p[1])**2+(Y-p[2])**2)/2/p[3]**2)+p[4]-c).ravel(),[c.max()-np.median(c),x,y,f/2.355,np.median(c)])
    return abs(r.x[3])*2.355
def flat(im,b=48):
    ny,nx=im.shape; gy,gx=max(ny//b,2),max(nx//b,2); g=np.zeros((gy,gx))
    for j in range(gy):
        for i in range(gx): 
            v=im[j*ny//gy:(j+1)*ny//gy,i*nx//gx:(i+1)*nx//gx]; g[j,i]=np.nanmedian(v)
    g=ndi.median_filter(g,3); yy=(np.arange(ny)+.5)*gy/ny-.5; xx=(np.arange(nx)+.5)*gx/nx-.5
    return im-ndi.map_coordinates(g,np.meshgrid(yy,xx,indexing='ij'),order=1,mode='nearest')
class Chip: pass
def load(key):
    f=f'{D}/im-{key}.fits' if not key.startswith('cfht') else f'{D}/{key}.fits'
    H=fits.open(f); ph=H[0].header; best=None
    c0=L['M09'] if key.startswith('cfht') else None
    for h in H:
        if h.data is None: continue
        w=WCS(h.header)
        if c0:
            x,y=w.all_world2pix(c0['ra_deg'],c0['dec_deg'],0)
            if not(0<x<h.data.shape[1] and 0<y<h.data.shape[0]): continue
        best=h
    C=Chip(); C.w=WCS(best.header); d=best.data.astype(float); C.ext=best.header.get('EXTNAME'); C.key=key
    if c0:
        t0=datetime.fromisoformat(ph['DATE-OBS'])
        hh,mm,ss=ph['UTC-OBS'].split(':'); t0+=timedelta(hours=int(hh),minutes=int(mm),seconds=float(ss)); C.tf='DATE-OBS + UTC-OBS (start) + EXPTIME/2'; C.dq=None; band='i'
    else:
        t0=datetime.fromisoformat(ph['DATE-OBS'][:26]); C.tf='DATE-OBS (start) + EXPTIME/2'; band=ph['FILTER'][0]
        q=fits.open(f'{D}/dq-{key}.fits'); C.dq=[h.data for h in q if h.data is not None][0]
    mid=t0+timedelta(seconds=ph['EXPTIME']/2); C.exp=ph['EXPTIME']; C.mid=mid.isoformat(timespec='milliseconds')+'Z'; C.band=band
    yr=2000+(mid-datetime(2000,1,1,12)).total_seconds()/86400/365.25
    C.sat=np.nanpercentile(d,99.999)
    C.im=flat(d); C.pix=np.sqrt(abs(np.linalg.det(C.w.pixel_scale_matrix)))*3600
    gk='cfht' if c0 else ('420185-N1' if key.startswith('42018') else key)
    G=rd(f'{D}/gaia-{gk}.csv'); P=rd(f'{D}/ps-{gk}.csv'); dt=yr-2016.0
    pr=np.nan_to_num(G['pmra']); pd=np.nan_to_num(G['pmdec']); C.gd=G['dec']+pd*dt/3.6e6; C.gr=G['ra']+pr*dt/3.6e6/np.cos(np.radians(G['dec'])); C.gm=G['phot_g_mean_mag']; C.P=P
    C.gx,C.gy=C.w.all_world2pix(C.gr,C.gd,0)
    ny,nx=C.im.shape; m=(C.gx>30)&(C.gx<nx-30)&(C.gy>30)&(C.gy<ny-30)&(C.gm<20.6)&(C.gm>16)&np.isfinite(G['pmra'])
    # FWHM first
    ii=np.where(m)[0]; fw=0.9/C.pix
    fs=[]
    for i in ii[np.argsort(C.gm[ii])][:200]:
        x,y=int(round(C.gx[i])),int(round(C.gy[i])); c=C.im[y-9:y+10,x-9:x+10]; j=np.unravel_index(c.argmax(),c.shape)
        v=gfit(C.im,x+j[1]-9,y+j[0]-9,fw) if d[y-9:y+10,x-9:x+10].max()<30000+np.median(d) else np.nan
        fs.append(v)
    fs=np.array(fs); C.fwhm=np.nanmedian(fs[(fs>1.5)&(fs<15)]); f=C.fwhm
    C.r=0.68*f; C.ri=3*f; C.ro=5*f; C.sig=f/2.355
    S=[]
    for i in ii:
        sx,sy=int(round(C.gx[i])),int(round(C.gy[i])); k=int(max(5,1.2/C.pix)); c=ndi.gaussian_filter(C.im[sy-k:sy+k+1,sx-k:sx+k+1],1); j=np.unravel_index(c.argmax(),c.shape)
        x,y=cen(C.im,sx+j[1]-k,sy+j[0]-k,C.sig,C.ri,C.ro)
        if not np.isfinite(x): continue
        if d[sy-9:sy+10,sx-9:sx+10].max()>30000+np.median(d): continue
        g=np.hypot(C.gx-C.gx[i],C.gy-C.gy[i]); g[i]=99
        if ((g<2.5*f)&(C.gm<C.gm[i]+3)).any(): continue
        S.append((i,x,y,ap(C.im,x,y,C.r,C.ri,C.ro)))
    S=np.array(S); C.S=S; i=S[:,0].astype(int); C.si=i
    ra,de=C.w.all_pix2world(S[:,1],S[:,2],0); cd=np.cos(np.radians(C.gd[i]))
    C.dx=(C.gr[i]-ra)*3600*cd; C.dy=(C.gd[i]-de)*3600; C.sx=(S[:,1]-nx/2)/1000; C.sy=(S[:,2]-ny/2)/1000; C.nx,C.ny=nx,ny
    ok=np.hypot(C.dx-np.median(C.dx),C.dy-np.median(C.dy))<0.5
    res={}
    def A(x,y,o): return np.stack([x**a*y**b for a in range(o+1) for b in range(o+1-a)],-1)
    for _ in range(6):
        for o in (1,2,3):
            M=A(C.sx[ok],C.sy[ok],o)
            if ok.sum()<M.shape[1]*3: continue
            Q=M@np.linalg.pinv(M); lv=1-np.diag(Q); ex=(C.dx[ok]-Q@C.dx[ok])/lv; ey=(C.dy[ok]-Q@C.dy[ok])/lv
            res[o]=(np.std(ex),np.std(ey))
        o=min(res,key=lambda k:sum(np.square(res[k]))); M=A(C.sx[ok],C.sy[ok],o); I=np.linalg.pinv(M); px,py=I@C.dx[ok],I@C.dy[ok]
        ex=C.dx-A(C.sx,C.sy,o)@px; ey=C.dy-A(C.sx,C.sy,o)@py; sx=max(1.4826*np.median(abs(ex[ok])),.005); sy=max(1.4826*np.median(abs(ey[ok])),.005)
        n=(abs(ex)<3.5*sx)&(abs(ey)<3.5*sy)
        if (n==ok).all(): break
        ok=n
    C.o=o; C.nst=int(ok.sum()); C.loo=res[o]; C.med=(float(np.median(C.dx[ok])),float(np.median(C.dy[ok])))
    def sky(x,y):
        r,dd=C.w.all_pix2world(x,y,0); v=A(np.array([(x-nx/2)/1000]),np.array([(y-ny/2)/1000]),o); e=np.sqrt((v@np.linalg.pinv(M.T@M)@v.T).item())
        return float(r+(v@px).item()/3600/np.cos(np.radians(dd))),float(dd+(v@py).item()/3600),e*res[o][0],e*res[o][1],float(r),float(dd)
    C.sky=sky
    # zero point, PS1 same band
    # sky -> pixel with the median header offset taken out (true sky = header + med)
    C.s2p=lambda r,dd: C.w.all_world2pix(np.asarray(r)-C.med[0]/3600/np.cos(np.radians(dd)),np.asarray(dd)-C.med[1]/3600,0)
    C.gx,C.gy=C.s2p(C.gr,C.gd)
    X,Y=C.s2p(P['raMean'],P['decMean']); pm=P[band+'MeanPSFMag']; z=[]
    star=abs(P["iMeanPSFMag"]-P["iMeanKronMag"])<0.15; tree=list(zip(S[:,1],S[:,2],S[:,3]))
    for x,y,fl in tree:
        q=np.hypot(X-x,Y-y); j=q.argmin()
        if q[j]*C.pix<0.8 and star[j] and 16<pm[j]<21 and fl>0: z.append(pm[j]+2.5*np.log10(fl))
    C.zp=np.median(z); C.zs=1.4826*np.median(abs(np.array(z)-C.zp)); C.nz=len(z); C.PX,C.PY=X,Y; C.d=d
    # star stamp for planting: brightest unsaturated clean
    use=[t for t,k in zip(S,ok) if k and 17<C.gm[int(t[0])]<18.8] or [t for t,k in zip(S,ok) if k]
    n=int(4*f); st=[]
    for t in use:
        xi,yi=int(round(t[1])),int(round(t[2]))
        if min(xi,yi)>n+2 and xi+n<nx-2 and yi+n<ny-2:
            c=C.im[yi-n:yi+n+1,xi-n:xi+n+1]
            c=ndi.shift(c,(yi-t[2],xi-t[1]),order=3,mode='nearest')/t[3]; st.append(c)
    C.psf=np.median(st,0); C.psf-=np.median(C.psf[0]); C.npsf=len(st)
    k=int(C.r+2); yy,xx=np.mgrid[-k:k+1,-k:k+1]; C.K=np.clip(C.r+.5-np.hypot(xx,yy),0,1)
    print(key,'fwhm%.2fpx %.2f"'%(f,f*C.pix),'stars',C.nst,'order',o,'loo',np.round(C.loo,3),'offset',np.round(C.med,3),'zp%.3f+-%.3f n%d'%(C.zp,C.zs,C.nz),C.mid,flush=True)
    return C
def peaks(im,K,x,y,R,mind):
    n=int(R+3); xi,yi=int(round(x)),int(round(y)); m=len(K)//2+n
    c=im[yi-m:yi+m+1,xi-m:xi+m+1]; s=ndi.convolve(np.nan_to_num(c),K); mx=ndi.maximum_filter(s,size=3); p=[]
    for j,i in zip(*np.where((s==mx))):
        X,Y=xi-m+i,yi-m+j
        if np.hypot(X-x,Y-y)<=R+1: p.append((s[j,i],X,Y))
    p.sort(reverse=True); o=[]
    for q in p:
        if all(np.hypot(q[1]-t[1],q[2]-t[2])>mind for t in o): o.append(q)
    return o[:5]
def blanks(im,x,y,px,py,pix,n,rmin,rmax,away,margin):
    o=[]
    for _ in range(60000):
        r=np.sqrt(rng.uniform(rmin**2,rmax**2)); t=rng.uniform(0,2*np.pi); X,Y=x+r*np.cos(t),y+r*np.sin(t)
        if X<margin or Y<margin or X>im.shape[1]-margin or Y>im.shape[0]-margin: continue
        if (np.hypot(px-X,py-Y)<away).any(): continue
        o.append((X,Y))
        if len(o)==n: break
    return o
def do(m,C):
    p=L[m]; f=C.fwhm; x0,y0=map(float,C.s2p(p['ra_deg'],p['dec_deg']))
    e=dict(id=m,image=p['image'],chip=C.key,band=C.band,utc_mid=C.mid,time_fields=C.tf,exptime=C.exp,fwhm_arcsec=round(f*C.pix,3),aperture_radius_arcsec=round(C.r*C.pix,3),tie=dict(stars=C.nst,order=C.o,loo=[round(v,4) for v in C.loo],header_minus_gaia=[round(-v,3) for v in C.med]),place_xy=[round(x0,1),round(y0,1)])
    ax=np.r_[C.gx[C.gm<21.5],C.PX]; ay=np.r_[C.gy[C.gm<21.5],C.PY]; g=np.isfinite(ax); ax,ay=ax[g],ay[g]
    B=blanks(C.im,x0,y0,ax,ay,C.pix,400,6/C.pix,75/C.pix,3.2/C.pix+f,int(6*f))
    v=np.array([ap(C.im,a,b,C.r,C.ri,C.ro) for a,b in B]); v=v[np.isfinite(v)]
    md=np.median(v); s=1.4826*np.median(abs(v-md)); k=abs(v-md)<4*s; s=np.std(v[k])/0.9995; e['blank_places']=len(v); e['blank_scatter_adu']=round(s,2); e['limit_5sigma_mag']=round(float(C.zp-2.5*np.log10(5*s)),2)
    R=3/C.pix
    fm=[]
    for a,b in B[:300]:
        q=peaks(C.im,C.K,a,b,R,f)
        fm.append(max([ap(C.im,t[1],t[2],C.r,C.ri,C.ro)/s for t in q[:3]] or [0]))
    fm=np.array(fm); src=[]
    for q in peaks(C.im,C.K,x0,y0,R,f):
        x,y=cen(C.im,q[1],q[2],C.sig,C.ri,C.ro,maxmove=f)
        fl_=not np.isfinite(x)
        if fl_: x,y=q[1],q[2]
        if np.hypot(x-x0,y-y0)>R+0.3/C.pix: continue
        fl=ap(C.im,x,y,C.r,C.ri,C.ro); sn=fl/s
        if sn<3 or any(np.hypot(x-t['x'],y-t['y'])<f*.7 for t in src): continue
        ra,de,te,td,hr,hd=C.sky(x,y); xi,yi=int(round(x)),int(round(y))
        c=[]
        for a,b in B[:200]:  # planted copies
            n=C.psf.shape[0]//2; ai,bi=int(round(a)),int(round(b)); sb=rng.uniform(-.5,.5,2)
            if ai-n-20<0 or bi-n-20<0 or ai+n+20>=C.nx or bi+n+20>=C.ny: continue
            cc=C.im[bi-n-15:bi+n+16,ai-n-15:ai+n+16].copy(); cc[15:-15,15:-15]+=fl*ndi.shift(C.psf,(sb[1],sb[0]),order=1,mode='nearest')
            u=cen(cc,n+15+sb[0],n+15+sb[1],C.sig,C.ri,C.ro,maxmove=f)
            if np.isfinite(u[0]): c.append((u[0]-n-15-sb[0],u[1]-n-15-sb[1],gfit(cc,n+15,n+15,f)/f))
        c=np.array(c); ce=1.4826*np.median(abs(c[:,:2]-np.median(c[:,:2],0)),0).mean()*C.pix
        cosd=np.cos(np.radians(de)); fl0=0.03 if C.dq is not None else 0.02
        gd=np.hypot(C.gx-x,C.gy-y)*C.pix; dq=None
        if C.dq is not None:
            w=C.dq[yi-3:yi+4,xi-3:xi+4]; dq={int(a):int(b) for a,b in zip(*np.unique(w,return_counts=True))}
        src.append(dict(x=float(x),y=float(y),snr=round(float(sn),2),centroid_ok=not fl_,ra_deg=round(ra,7),dec_deg=round(de,7),header_ra=round(hr,7),header_dec=round(hd,7),err_ra_arcsec=round(float(np.hypot(np.hypot(ce,te),fl0)),3),err_dec_arcsec=round(float(np.hypot(np.hypot(ce,td),fl0)),3),centroid_err=round(float(ce),3),mag=round(float(C.zp-2.5*np.log10(fl)),2),mag_err=round(float(np.hypot(1.086/sn,C.zs)),2),width_ratio=round(float(gfit(C.im,x,y,f)/f),2),planted_width_95=[round(float(z),2) for z in np.percentile(c[:,2],[2.5,97.5])],chance_false_peak=round(float((fm>=sn).mean()),4),dist_from_place_arcsec=round(float(np.hypot(x-x0,y-y0)*C.pix),2),nearest_gaia_arcsec=round(float(np.nanmin(gd)),2),dq_7x7=dq,edge_px=int(min(x,y,C.nx-x,C.ny-y))))
    e['sources']=src
    # stack
    sf=f'{D}/stack-{m}.fits'
    if os.path.exists(sf):
        h=fits.open(sf)[0]; w=WCS(h.header).celestial; d=h.data; pts=[(t['ra_deg'],t['dec_deg']) for t in src] or [(p['ra_deg'],p['dec_deg'])]; o=[]
        for (r,dd) in pts:
            X,Y=map(float,w.all_world2pix(r,dd,0)); q={}
            for b,im in zip('griz',d):
                if not np.any(im) : q[b]='empty'; continue
                im=im.astype(float); vv=np.array([ap(im,a,bb,3.2,14,22) for a,bb in rng.uniform(30,170,(500,2))]); mm=np.nanmedian(vv); ss=1.4826*np.nanmedian(abs(vv-mm)); kk=vv<mm+3*ss; mm=np.median(vv[kk]); ss=1.4826*np.median(abs(vv[kk]-mm))
                val=ap(im,X,Y,3.2,14,22); 
                q[b]=dict(snr=round(val/ss,1),mag=round(22.5-2.5*np.log10(val/.75),2) if val>0 else None,lim5=round(22.5-2.5*np.log10(5*ss/.75),2),peak1as=round(max([ap(im,X+i,Y+j,3.2,14,22) for i in range(-4,5) for j in range(-4,5) if i*i+j*j<=15])/ss,1))
            o.append(q)
        e['stack_dr10']=o
    return e
np.set_printoptions(legacy='1.25')
def main():
    ks={}; out=[]
    for m,k in JOBS: ks.setdefault(k,[]).append(m)
    for k,ms in ks.items():
        if k.startswith('cfht') and not os.path.exists(f'{D}/{k}.fits'): print('missing',k); continue
        try: C=load(k)
        except Exception as x: import traceback; traceback.print_exc(); continue
        for m in ms:
            e=do(m,C); out.append(e); print(m,'lim',e['limit_5sigma_mag'],'n',len(e['sources']))
            for i,t in enumerate(e['sources']): print('   ',{a:b for a,b in t.items() if a not in('x','y','header_ra','header_dec')},'\n      STACK',e.get('stack_dr10',[None]*9)[i])
            if not e['sources']: print('    none; STACK',e.get('stack_dr10'))
        json.dump(out,open(OUT,'w'),indent=1,default=float)
if __name__=='__main__': main()
