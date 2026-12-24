"""A32 second measurement: empirical PSF fit, Gaia DR3 tie (header TPV + polynomial). 0-based pixels."""
import sys,os,json,time,io,warnings
import numpy as np, requests, sep
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time,TimeDelta
from astropy.coordinates import get_body_barycentric
from astropy.table import Table
from scipy.ndimage import map_coordinates, spline_filter, shift as ndshift
from scipy.spatial import cKDTree
from scipy.signal import fftconvolve
warnings.filterwarnings('ignore')
HERE=os.path.dirname(os.path.abspath(__file__)); S=os.path.dirname(HERE); TMP=HERE+'/A32_tmp'
L="""c4d_180505_025518 decam-742574-S15 r 172.371 -24.516
c4d_190129_050548 decam-817176-S19 r 179.842 -27.201
c4d_190129_050647 decam-817177-N24 r 179.842 -27.201
c4d_190129_090510 decam-817365-S19 z 179.839 -27.203
c4d_190224_080229 decam-827105-N13 z 179.182 -27.328
c4d_190712_000349 decam-872542-S8 z 177.243 -25.102
c4d_210301_080100 decam-970178-N18 i 189.342 -30.448
c4d_210302_063613 decam-970416-S23 i 189.313 -30.447"""
PS=0.263; H=12  # stamp half size
def gaia(chip,ra,dec):
    f=f'{TMP}/{chip}.gaia.csv'
    if not os.path.exists(f):
        q=f"SELECT source_id,ra,dec,pmra,pmdec,parallax,phot_g_mean_mag,bp_rp,ruwe,ra_error,dec_error,pmra_error,pmdec_error FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.5f},{dec:.5f},0.19)) AND phot_g_mean_mag<21"
        for k in range(8):
            try:
                r=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),headers={'User-Agent':'astro-research-client/1.0'},timeout=60)
                if r.status_code==200 and r.text.startswith('source_id'): open(f,'w').write(r.text); break
                print('gaia',r.status_code)
            except Exception as e: print('gaia',type(e).__name__)
            time.sleep(5*(k+1))
    return Table.read(f,format='ascii.csv')
def tp(ra,dec,r0,d0):
    a=np.radians(np.asarray(ra)-r0);d=np.radians(dec);d0=np.radians(d0)
    c=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a)
    return np.degrees(np.cos(d)*np.sin(a)/c)*3600,np.degrees((np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(a))/c)*3600
def itp(x,y,r0,d0):
    x=np.radians(np.asarray(x)/3600);y=np.radians(np.asarray(y)/3600);d0=np.radians(d0)
    q=np.cos(d0)-y*np.sin(d0)
    return r0+np.degrees(np.arctan2(x,q)),np.degrees(np.arctan2((np.sin(d0)+y*np.cos(d0)),np.hypot(x,q)))
yy,xx=np.mgrid[-H:H+1,-H:H+1].astype(float)
class PSF:
    def __init__(s,arr): s.a=arr/arr.sum(); s.c=spline_filter(s.a,order=3); s.n=arr.shape[0]//2
    def at(s,dx,dy,h=None):  # model in stamp centred on integer pixel, source at +dx,+dy
        return map_coordinates(s.c,[yy-dy+s.n,xx-dx+s.n],order=3,prefilter=False,mode='constant')
    def grad(s,dx,dy):
        e=.05
        return s.at(dx,dy),(s.at(dx+e,dy)-s.at(dx-e,dy))/(2*e),(s.at(dx,dy+e)-s.at(dx,dy-e))/(2*e)
def fit(D,W,P,x,y,R,n=12,maxs=2.5):
    """weighted LSQ for x,y,flux,const. returns x,y,flux,bg,chi2r,ok"""
    x0,y0=x,y
    for i in range(n):
        ix,iy=int(round(x)),int(round(y))
        if ix<H or iy<H or ix>=D.shape[1]-H or iy>=D.shape[0]-H: return (np.nan,)*5+(False,)
        d=D[iy-H:iy+H+1,ix-H:ix+H+1]; w=W[iy-H:iy+H+1,ix-H:ix+H+1]*(np.hypot(xx-(x-ix),yy-(y-iy))<=R)
        m,gx,gy=P.grad(x-ix,y-iy)
        if i==0:
            A=np.stack([m,np.ones_like(m)]).reshape(2,-1)
            f,b=np.linalg.lstsq((A*w.ravel()).dot(A.T),(A*w.ravel()).dot(d.ravel()),rcond=None)[0]
        A=np.stack([m,np.ones_like(m),f*gx,f*gy]).reshape(4,-1)
        p=np.linalg.lstsq((A*w.ravel()).dot(A.T),(A*w.ravel()).dot(d.ravel()),rcond=None)[0]
        f,b=p[0],p[1]; sx,sy=np.clip(p[2:],-.7,.7); x+=sx;y+=sy
        if np.hypot(x-x0,y-y0)>maxs or not np.isfinite(x): return (np.nan,)*5+(False,)
        if max(abs(sx),abs(sy))<1e-3: break
    ix,iy=int(round(x)),int(round(y))
    if ix<H or iy<H or ix>=D.shape[1]-H or iy>=D.shape[0]-H: return (np.nan,)*5+(False,)
    r=D[iy-H:iy+H+1,ix-H:ix+H+1]-f*P.at(x-ix,y-iy)-b
    return x,y,f,b,(w*r*r).sum()/max((w>0).sum()-4,1),True
def shape(d,s,cx,cy):
    """gaussian weighted adaptive-free moments with fixed sigma s, on background-subtracted stamp"""
    w=np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*s*s)); t=(w*d).sum()
    mx=(w*d*(xx-cx)).sum()/t;my=(w*d*(yy-cy)).sum()/t
    a=(w*d*(xx-cx-mx)**2).sum()/t;b=(w*d*(yy-cy-my)**2).sum()/t;c=(w*d*(xx-cx-mx)*(yy-cy-my)).sum()/t
    # deconvolve weight
    M=np.array([[a,c],[c,b]]); 
    try: 
        C=np.linalg.inv(np.linalg.inv(M)-np.eye(2)/s**2); ev=np.linalg.eigvalsh(C)
        return (np.sqrt((ev[0]*ev[1])**.5),np.sqrt(ev[0]/ev[1])) if ev[0]>0 else (np.nan,np.nan)
    except Exception: return np.nan,np.nan
def run(line):
    img,chip,band,ra0,dec0=line.split(); ra0=float(ra0);dec0=float(dec0)
    rng=np.random.default_rng(32)
    h=fits.open(f'{S}/img/{chip}.image.fits'); ph=h[0].header; D=h[-1].data.astype('f4'); hd=h[-1].header
    Q=fits.open(f'{S}/img/{chip}.dq.fits')[-1].data.astype(int); ny,nx=D.shape
    t0=Time(ph['DATE-OBS'],scale='utc'); tm=t0+TimeDelta(ph['EXPTIME']/2,format='sec')
    tos=Time(ph['OPENSHUT'],scale='utc'); tme=Time(ph['MJD-END'],format='mjd',scale='utc')
    bad=np.isin(Q,[1,3,4,6])|~np.isfinite(D); D=np.where(np.isfinite(D),D,0).astype('f4')
    bk=sep.Background(D.copy(order='C'),mask=bad,bw=64,bh=64); B=(D-bk.back()).astype('f4'); rms=bk.rms(); sky=float(np.median(rms))
    obj=sep.extract(B,1.5,err=rms,mask=bad,minarea=5)
    w=WCS(hd); r0,d0=[float(v) for v in w.all_pix2world(nx/2,ny/2,0)]
    G=gaia(chip,r0,d0)
    G=G[~np.ma.getmaskarray(G['pmra'])] if hasattr(G['pmra'],'mask') else G
    dt=tm.tcb.jyear-2016.0; cd=np.cos(np.radians(G['dec']))
    E=get_body_barycentric('earth',tm).xyz.to('au').value
    a=np.radians(np.array(G['ra'],float));d=np.radians(np.array(G['dec'],float)); plx=np.maximum(np.array(G['parallax'],float),0)
    pa=plx*(E[0]*np.sin(a)-E[1]*np.cos(a)); pd=plx*(E[0]*np.cos(a)*np.sin(d)+E[1]*np.sin(a)*np.sin(d)-E[2]*np.cos(d))
    gra=np.array(G['ra']+(G['pmra']*dt+pa)/3.6e6/cd); gde=np.array(G['dec']+(G['pmdec']*dt+pd)/3.6e6); gm=np.array(G['phot_g_mean_mag'],float)
    gx,gy=tp(gra,gde,r0,d0)
    # rough match by offset histogram
    big=obj[np.argsort(-obj['flux'])[:600]]
    hx,hy=tp(*w.all_pix2world(big['x'],big['y'],0),r0,d0)
    br=gm<20; dx=(gx[br][:,None]-hx).ravel(); dy=(gy[br][:,None]-hy).ravel(); k=(abs(dx)<20)&(abs(dy)<20)
    hh,ex,ey=np.histogram2d(dx[k],dy[k],bins=80,range=[[-20,20]]*2); i,j=np.unravel_index(hh.argmax(),hh.shape); ox,oy=ex[i]+.25,ey[j]+.25
    n=(abs(dx-ox)<.8)&(abs(dy-oy)<.8); ox,oy=np.median(dx[n]),np.median(dy[n])
    ax,ay=tp(*w.all_pix2world(obj['x'],obj['y'],0),r0,d0)
    T=cKDTree(np.c_[ax+ox,ay+oy]); dd,ii=T.query(np.c_[gx,gy]); ok=dd<1.0
    gi=np.where(ok)[0]; oi=ii[ok]; sx=obj['x'][oi].astype(float); sy=obj['y'][oi].astype(float); sm=gm[gi]
    # PSF stars
    alltree=cKDTree(np.c_[obj['x'],obj['y']])
    def clean(x,y,r=6):
        ix,iy=int(round(x)),int(round(y)); q=Q[max(iy-r,0):iy+r+1,max(ix-r,0):ix+r+1]; return not np.isin(q,[1,3,4,5,6,8]).any()
    edge=(sx>20)&(sy>20)&(sx<nx-20)&(sy<ny-20)
    # object predicted pixel
    from scipy.optimize import fsolve
    X0,Y0=tp(ra0,dec0,r0,d0)
    ff=lambda p:np.array(tp(*w.all_pix2world(p[0],p[1],0),r0,d0))+[ox-X0,oy-Y0]
    px,py=fsolve(ff,[nx/2,ny/2])
    peak=obj['peak'][oi]; fl=obj['flux'][oi]
    iso=np.array([sum((obj['flux'][alltree.query_ball_point([x,y],14)]))<1.03*f+0 for x,y,f in zip(sx,sy,fl)])
    cl=np.array([clean(x,y,8) for x,y in zip(sx,sy)])
    cand=np.where(edge&iso&cl&(peak>25*sky))[0]; dist=np.hypot(sx[cand]-px,sy[cand]-py)
    use=cand[np.argsort(dist)[:60]]; psfr=float(np.sort(dist)[:60].max())
    W=(np.where(bad,0,1/rms**2)).astype('f4')
    cx=sx[use].copy();cy=sy[use].copy(); K=H+4; P=None
    for it in range(6):
        st=[]
        for q in range(len(use)):
            ix,iy=int(round(cx[q])),int(round(cy[q]))
            if ix<K or iy<K or ix>=nx-K or iy>=ny-K: continue
            s=B[iy-K:iy+K+1,ix-K:ix+K+1]; s=ndshift(s,[iy-cy[q],ix-cx[q]],order=3,mode='nearest')
            Y,X=np.mgrid[-K:K+1,-K:K+1]; rr=np.hypot(X,Y); s=s-np.median(s[(rr>11)&(rr<16)]); st.append(s/s[rr<7].sum())
        st=np.array(st); med=np.median(st,0); mad=1.48*np.median(abs(st-med),0)+1e-6
        m=np.ma.masked_where(abs(st-med)>3*mad,st).mean(0).filled(0)
        # centre stack by its windowed centroid
        for _ in range(5):
            g=np.exp(-(X**2+Y**2)/(2*2.2**2)); t=(g*m).sum(); m=ndshift(m,[-2*(g*m*Y).sum()/t*.7,-2*(g*m*X).sum()/t*.7],order=3,mode='nearest')
        P=PSF(m)
        for q in range(len(use)):
            r=fit(B,W,P,cx[q],cy[q],7); 
            if r[5]: cx[q],cy[q]=r[0],r[1]
    core=P.a[K-H:K+H+1,K-H:K+H+1]
    half=(m>m.max()/2).sum(); fwhm=2*np.sqrt(half/np.pi)
    R=max(4.5,1.3*fwhm)
    # fit all gaia stars unsaturated
    ga=np.where(edge&(sm<20.7)&np.array([clean(x,y,3) for x,y in zip(sx,sy)]))[0]
    F=np.array([fit(B,W/(1+np.maximum(0,0))if False else W,P,sx[q],sy[q],R)[:5] for q in ga],float); 
    fin=np.isfinite(F[:,0]); ga=ga[fin];F=F[fin]
    g=gi[ga]; ux,uy=tp(*w.all_pix2world(F[:,0],F[:,1],0),r0,d0)
    mag=gm[g]; sig=np.hypot(0.012,1.2*fwhm/2.355*sky*np.sqrt(4*np.pi)*fwhm/2.355/np.maximum(F[:,2],1)*PS)
    for nm in ('ra_error','dec_error'): pass
    gsig=np.array(np.hypot(np.hypot(G['ra_error'],G['dec_error'])[g],np.hypot(G['pmra_error'],G['pmdec_error'])[g]*dt))/1000/1.4; sig=np.hypot(sig,gsig)
    ruw=np.array(G['ruwe'],float)[g]
    un=(F[:,0]-nx/2)/2000; vn=(F[:,1]-ny/2)/2000
    def basis(u,v,o): return np.stack([u**i*v**j for i in range(o+1) for j in range(o+1-i)],-1)
    rx=gx[g]-ux; ry=gy[g]-uy
    def solve(o,sel0):
        k=sel0.copy(); A=basis(un,vn,o)
        for _ in range(12):
            c1=np.linalg.lstsq(A[k]/sig[k,None],rx[k]/sig[k],rcond=None)[0];c2=np.linalg.lstsq(A[k]/sig[k,None],ry[k]/sig[k],rcond=None)[0]
            e1=rx-A@c1;e2=ry-A@c2; s1=1.48*np.median(abs(e1[k]/sig[k]));s2=1.48*np.median(abs(e2[k]/sig[k]))
            k2=sel0&(abs(e1/sig)<3*max(s1,1))&(abs(e2/sig)<3*max(s2,1))&(np.hypot(e1,e2)<.3)
            if (k2==k).all(): break
            k=k2
        cov=np.linalg.inv((A[k]/sig[k,None]).T@(A[k]/sig[k,None]))
        return c1,c2,k,e1,e2,cov
    sel=(ruw<1.4)&(mag<20)
    out={}
    for o in (1,2,3): out[o]=solve(o,sel)
    o=2 if out[2][2].sum()>=20 else 1
    c1,c2,k,e1,e2,cov=out[o]
    def sky_(x,y,o_=None):
        q=out[o_ or o]; A=basis((np.atleast_1d(x)-nx/2)/2000,(np.atleast_1d(y)-ny/2)/2000,o_ or o)
        a_,b_=tp(*w.all_pix2world(x,y,0),r0,d0); return a_+(A@q[0])[0],b_+(A@q[1])[0]
    A0=basis(np.atleast_1d((px-nx/2)/2000),np.atleast_1d((py-ny/2)/2000),o)[0]
    chi=[np.sqrt(np.mean((e[k]/sig[k])**2)) for e in (e1,e2)]
    tie=[float(np.sqrt(A0@cov@A0)*max(1,c)) for c in chi]
    # refined predicted pixel
    ff=lambda p:np.array(sky_(p[0],p[1]))-[X0,Y0]
    px,py=fsolve(ff,[px,py])
    # tie check
    chk={}
    for lo,hi in ((17,19),(19,20.5),(17,20.5)):
        z=(mag>=lo)&(mag<hi)&(np.hypot(e1,e2)<.5); chk[f'{lo}-{hi}']=[int(z.sum())]+[round(float(v),4) for v in (np.median(e1[z]),np.median(e2[z]),1.48*np.median(abs(e1[z]-np.median(e1[z]))),1.48*np.median(abs(e2[z]-np.median(e2[z]))))]
    lz=np.hypot(F[k,0]-px,F[k,1]-py)<700; loc=[int(lz.sum()),round(float(np.median(e1[k][lz])),4),round(float(np.median(e2[k][lz])),4)] if lz.sum()>2 else [int(lz.sum())]
    # matched-filter map around place
    kr=core*(np.hypot(xx,yy)<=R); kr=kr-0; 
    I=np.where(bad,0,B); good=(~bad).astype(float)
    x1,x2=max(0,int(px)-400),min(nx,int(px)+400);y1,y2=max(0,int(py)-400),min(ny,int(py)+400)
    sub=I[y1:y2,x1:x2]; mf=fftconvolve(sub,kr[::-1,::-1],mode='same')/fftconvolve(good[y1:y2,x1:x2],(kr**2)[::-1,::-1],mode='same').clip(1e-4)
    # blank places
    seg=np.zeros((ny,nx),bool)
    o2,sg=sep.extract(B,1.5,err=rms,mask=bad,minarea=5,segmentation_map=True); seg=sg>0
    blank=[]
    tr=0
    while len(blank)<400 and tr<40000:
        tr+=1; X_,Y_=px+rng.uniform(-600,600),py+rng.uniform(-600,600)
        ix,iy=int(round(X_)),int(round(Y_))
        if ix<16 or iy<16 or ix>=nx-16 or iy>=ny-16 or np.hypot(X_-px,Y_-py)<25: continue
        q=slice(iy-9,iy+10),slice(ix-9,ix+10)
        if seg[q].any() or bad[q].any(): continue
        blank.append((X_,Y_))
    blank=np.array(blank)
    def fixflux(D_,x,y):
        ix,iy=int(round(x)),int(round(y)); d=D_[iy-H:iy+H+1,ix-H:ix+H+1];w_=W[iy-H:iy+H+1,ix-H:ix+H+1]*(np.hypot(xx-(x-ix),yy-(y-iy))<=R)
        A=np.stack([P.at(x-ix,y-iy),np.ones_like(d)]).reshape(2,-1); return np.linalg.lstsq((A*w_.ravel())@A.T,(A*w_.ravel())@d.ravel(),rcond=None)[0][0]
    bf=np.array([fixflux(B,*b) for b in blank]); sf=1.48*np.median(abs(bf-np.median(bf))); 
    import scipy.ndimage as nd
    mx=(nd.maximum_filter(mf,3)==mf); pk=[]
    for yy_,xx_ in zip(*np.where(mx)):
        X_,Y_=xx_+x1,yy_+y1; rr=np.hypot(X_-px,Y_-py)*PS
        if rr<5 and mf[yy_,xx_]>2.5*sf:
            r=fit(B,W,P,X_,Y_,R); sn=r[2]/sf if r[5] else mf[yy_,xx_]/sf
            t=sky_(r[0],r[1]) if r[5] else (np.nan,np.nan)
            pk.append(dict(x=round(float(r[0]),2),y=round(float(r[1]),2),px=[int(X_),int(Y_)],sn=round(float(sn),1),mf=round(float(mf[yy_,xx_]/sf),1),chi2=round(float(r[4]),2),dE=round(float(t[0]-X0),2),dN=round(float(t[1]-Y0),2),r=round(float(rr),2),dq=sorted({int(v) for v in Q[max(0,Y_-2):Y_+3,max(0,X_-2):X_+3].ravel()}-{0})))
    pk.sort(key=lambda q:-q['sn'])
    zp=np.median(mag[k]+2.5*np.log10(np.maximum(F[k,2],1)))
    res=dict(img=img,chip=chip,pred=[round(float(px),2),round(float(py),2)],off=[round(float(ox),2),round(float(oy),2)],fwhm_px=round(float(fwhm),2),npsf=len(use),psfr=round(psfr),order=o,n={q:int(out[q][2].sum()) for q in out},rms=[round(float(np.std(e[k])),4) for e in (e1,e2)],chi=[round(float(c),2) for c in chi],tie=[round(t,4) for t in tie],chk=chk,loc=loc,nblank=len(blank),lim5_G=round(float(zp-2.5*np.log10(5*sf)),2),peaks=pk[:8],t=[tm.isot,(tos-t0).sec,(tme-t0).sec-ph['EXPTIME']])
    ctx=dict(locals()); return res,ctx
def png(path,a):
    import zlib,struct
    a=np.clip(a,0,255).astype(np.uint8); raw=b''.join(b'\0'+r.tobytes() for r in a)
    c=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',a.shape[1],a.shape[0],8,0,0,0,0))+c(b'IDAT',zlib.compress(raw))+c(b'IEND',b''))
def finish(i):
    r,c=run(L.split('\n')[i]); rng=np.random.default_rng(7)
    B,W,P,R,Q,bad,sf,sky_,r0,d0,ny,nx,blank,sky,fwhm=[c[k] for k in 'B W P R Q bad sf sky_ r0 d0 ny nx blank sky fwhm'.split()]
    pk=[p for p in r['peaks'] if p['x']==p['x']][0]
    x,y,f,b,chi,_=fit(B,W,P,pk['x'],pk['y'],R)
    alt={}   # other set-ups
    for nm,Rr,WW in (('R-1',R-1,W),('R+2',R+2,W),('mask_cr',R,np.where(np.isin(Q,[5]),0,W))):
        q=fit(B,WW,P,x,y,Rr); alt[nm]=[round(float(q[0]-x),3),round(float(q[1]-y),3)]
    ix,iy=int(round(x)),int(round(y))
    def win(D,x,y,s=max(1.2,fwhm/2.355)):
        x0,y0=x,y
        for _ in range(30):
            jx,jy=int(round(x)),int(round(y)); d=D[jy-H:jy+H+1,jx-H:jx+H+1]; X=xx-(x-jx);Y=yy-(y-jy); rr=np.hypot(X,Y); bgd=np.median(d[(rr>8)&(rr<12)])
            g=np.exp(-rr**2/(2*s*s))*(rr<4*s); d=d-bgd; t=(g*d).sum()
            if t<=0: return np.nan,np.nan
            dx,dy=2*(g*d*X).sum()/t,2*(g*d*Y).sum()/t; x+=dx;y+=dy
            if np.hypot(x-x0,y-y0)>3: return np.nan,np.nan
            if abs(dx)+abs(dy)<1e-3: break
        return x,y
    wx,wy=win(B,x,y)
    # planted copies, carrying the mask pattern of the real place
    mp=W[iy-H:iy+H+1,ix-H:ix+H+1]>0
    res=[];wr=[];sh=[]
    SS=1.5*fwhm/2.355
    for X_,Y_ in blank:
        jx,jy=int(round(X_)),int(round(Y_)); ox,oy=rng.uniform(-.5,.5,2)
        s=slice(jy-2*H,jy+2*H+1),slice(jx-2*H,jx+2*H+1)
        if jx<2*H or jy<2*H or jx>=nx-2*H or jy>=ny-2*H: continue
        d=B[s].copy(); w=W[s].copy(); d[H:3*H+1,H:3*H+1]+=f*P.at(ox,oy); 
        mm=np.ones_like(w); mm[H:3*H+1,H:3*H+1]=mp; w=w*mm
        q=fit(d,w,P,2*H+ox+rng.normal(0,.4),2*H+oy+rng.normal(0,.4),R); res.append((q[0]-2*H-ox,q[1]-2*H-oy,q[2]))
        v=win(d,2*H+ox,2*H+oy); wr.append((v[0]-2*H-ox,v[1]-2*H-oy))
        cc=d[H:3*H+1,H:3*H+1]; rr=np.hypot(xx,yy); sh.append(shape(cc-np.median(cc[(rr>8)]),SS,ox,oy))
    res=np.array(res);wr=np.array(wr);sh=np.array(sh); fin=np.isfinite(res[:,0])&(np.hypot(res[:,0],res[:,1])<2)
    rs=lambda v:float(1.48*np.nanmedian(abs(v-np.nanmedian(v))))
    ex=[max(rs(res[fin,j]),float(np.sqrt(np.mean(np.clip(res[fin,j],-3*rs(res[fin,j]),3*rs(res[fin,j]))**2)))) for j in (0,1)]
    # shape against stars and planted copies
    st=[];
    for q in c['use']:
        a,bb=c['cx'][list(c['use']).index(q)],c['cy'][list(c['use']).index(q)]; jx,jy=int(round(a)),int(round(bb)); d=B[jy-H:jy+H+1,jx-H:jx+H+1]; st.append(shape(d-np.median(d[np.hypot(xx,yy)>9]),SS,a-jx,bb-jy))
    st=np.nanmedian(np.array(st),0); d=B[iy-H:iy+H+1,ix-H:ix+H+1]; rr=np.hypot(xx,yy); so=shape(np.where(mp,d-np.median(d[(rr>8)&mp]),0),SS,x-ix,y-iy)
    # neighbours within 3 arcsec after taking the source out
    B2=B.copy(); jj,ii=np.mgrid[iy-H:iy+H+1,ix-H:ix+H+1]; B2[jj,ii]-=f*P.at(x-ix,y-iy)
    nb=[]
    for qy in range(iy-12,iy+13):
        for qx in range(ix-12,ix+13):
            if np.hypot(qx-x,qy-y)*PS<=3 and not bad[qy-1:qy+2,qx-1:qx+2].any() and qx>=H and qy>=H and qx<nx-H and qy<ny-H:
                nb.append((c['fixflux'](B2,qx,qy)/f,float(np.hypot(qx-x,qy-y)*PS),qx,qy))
    nb.sort(reverse=True); nb=nb[0]
    # nearest Gaia entry
    X,Y=sky_(x,y); gd=np.hypot(c['gx']-X,c['gy']-Y); 
    # edge stretch: mean (Gaia - measured) of stars at x=12.5..19.6 on five other chips (A32_edge.py)
    if x<20: X,Y=X+EDGE_COR[0],Y+EDGE_COR[1]
    ra,de=itp(X,Y,r0,d0); X3,Y3=sky_(x,y,3);X1,Y1=sky_(x,y,1)
    if x<20: X3,X1=X3+EDGE_COR[0],X1+EDGE_COR[0]; Y3,Y1=Y3+EDGE_COR[1],Y1+EDGE_COR[1]
    # scale/rotation: errors to sky
    e=1.0; J=np.array([[sky_(x+.5,y)[0]-sky_(x-.5,y)[0],sky_(x,y+.5)[0]-sky_(x,y-.5)[0]],[sky_(x+.5,y)[1]-sky_(x-.5,y)[1],sky_(x,y+.5)[1]-sky_(x,y-.5)[1]]])
    cen=np.sqrt((J**2)@np.array(ex)**2)
    # colour slope of the tie, times 0.5 mag of unknown colour difference
    k=c['k']; col=np.array(np.ma.filled(c['G']['bp_rp'],np.nan),float)[c['g']]; zz=k&np.isfinite(col)&(col<3); cs=[float(np.polyfit(col[zz]-np.median(col[zz]),er[zz],1)[0]) for er in (c['e1'],c['e2'])]
    clr=[min(abs(v)*.5,.01) for v in cs]
    lo=r['loc']; locr=[max(.008,abs(X3-X)/2,abs(lo[1])),max(.008,abs(Y3-Y)/2,abs(lo[2]))]
    rowe=max(0,.0); edge=float(min(x,y,nx-1-x,ny-1-y))
    np.savez(f'{TMP}/tie{i}.npz',x=c['F'][:,0],y=c['F'][:,1],e1=c['e1'],e2=c['e2'],mag=c['mag'],J=J)
    edgeerr=[0.,0.]
    if edge<30:
        edgeerr=[.008,.02]
    tot=[float(np.sqrt(cen[j]**2+r['tie'][j]**2+locr[j]**2+clr[j]**2+edgeerr[j]**2)) for j in (0,1)]
    dq=sorted(((round(float(np.hypot(xq-x,yq-y)),1),int(Q[yq,xq])) for yq in range(max(iy-6,0),iy+7) for xq in range(max(ix-6,0),ix+7) if yq<ny and xq<nx and Q[yq,xq]!=0 and np.hypot(xq-x,yq-y)<=4))
    out=dict(image=r['img'],chip=r['chip'],utc_mid=c['tm'].isot,ra_deg=round(float(ra),7),dec_deg=round(float(de),7),rms_ra=round(tot[0],4),rms_dec=round(tot[1],4),
      err_parts=dict(centroid=[round(float(v),4) for v in cen],star_tie=r['tie'],local_distortion=[round(float(v),4) for v in locr],colour=[round(v,4) for v in clr],chip_edge=[round(v,4) for v in edgeerr]),
      sn=round(float(f/sf),1),x=round(float(x),3),y=round(float(y),3),n_gaia=r['n'][r['order']],gaia_rms_ra=r['rms'][0],gaia_rms_dec=r['rms'][1],
      width_ratio=round(float(so[0]/st[0]),2),axis_ratio=round(float(so[1]),2),planted_width_ratio_mean_sd=[round(float(np.nanmedian(sh[:,0])/st[0]),2),round(rs(sh[:,0])/float(st[0]),2)],planted_axis_ratio_p5_p50=[round(float(v),2) for v in np.nanpercentile(sh[:,1],[5,50])],star_axis_ratio=round(float(st[1]),2),
      flags=[dict(code=q[1],dist_px=q[0]) for q in dq[:12]],edge_px=round(edge,1),neighbour=dict(dist_arcsec=round(nb[1],2),rel_brightness=round(float(nb[0]),2),sn=round(float(nb[0]*f/sf),1)),
      extra=dict(chi2=round(float(chi),2),approx_mag_G_zeropoint=round(float(c['zp']-2.5*np.log10(f)),2),fwhm_px=r['fwhm_px'],centroid_err_px=[round(v,3) for v in ex],planted_bias_px=[round(float(np.median(res[fin,j])),3) for j in (0,1)],planted_ok=[int(fin.sum()),len(fin)],windowed_minus_psf_px=[round(float(wx-x),3),round(float(wy-y),3)],windowed_err_px=[round(rs(wr[:,j]),3) for j in (0,1)],alt_fit_px=alt,order3_minus_order2_arcsec=[round(float(X3-X),4),round(float(Y3-Y),4)],order1_minus_order2_arcsec=[round(float(X1-X),4),round(float(Y1-Y),4)],nearest_gaia=[round(float(gd.min()),2),round(float(c['gm'][gd.argmin()]),2)],gaia_check=r['chk'],gaia_local700=lo,openshut_minus_dateobs_s=round(r['t'][1],3),mjdend_minus_dateobs_minus_exptime_s=round(r['t'][2],4),pix_to_sky=[[round(float(v),4) for v in q] for q in J],peaks_within_5arcsec=r['peaks']),note='')
    s=np.zeros((81,81));  
    for yq in range(81):
        for xq in range(81):
            a_,b_=iy-40+yq,ix-40+xq
            if 0<=a_<ny and 0<=b_<nx: s[yq,xq]=B[a_,b_]
    return out,(s[::-1]/sky*20+80)
EDGE_COR=(0.0027,0.0815)  # arcsec E, N
if __name__=='__main__':
    for i in [int(a) for a in sys.argv[1:]] or range(8):
        o,s=finish(i); json.dump(o,open(f'{TMP}/o{i}.json','w')); np.save(f'{TMP}/im{i}.npy',s); print(i,'done',flush=True)
    if all(os.path.exists(f'{TMP}/o{i}.json') for i in range(8)):
        os_=[json.load(open(f'{TMP}/o{i}.json')) for i in range(8)]
        notes=json.load(open(f'{TMP}/notes.json')) if os.path.exists(f'{TMP}/notes.json') else {}
        for i,o in enumerate(os_): o['note']=notes.get(str(i),'')
        json.dump(dict(object='A32',method='Empirical PSF (3-sigma-clipped stack of 60 chip stars) least-squares fit; Gaia DR3 with proper motion and parallax; header TPV + 2nd order polynomial, same PSF fit on the Gaia stars; errors from planted copies of the star shape. Pixels 0-based.',positions=os_),open(f'{HERE}/A32.json','w'),indent=1)
        im=[np.kron(np.load(f'{TMP}/im{i}.npy'),np.ones((5,5))) for i in range(8)]; png(f'{TMP}/all.png',np.vstack([np.hstack(im[:4]),np.hstack(im[4:])]))
