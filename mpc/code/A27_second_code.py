"""Second, independent measurement of A27: Gaia tie + empirical (non-Gaussian) star shape.
usage: A27.py find | A27.py measure [chip ...]"""
import sys, os, io, json, time, warnings
import numpy as np, sep, requests
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time, TimeDelta
from astropy.table import Table
from astropy.coordinates import get_body_barycentric
from scipy.interpolate import RectBivariateSpline
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
warnings.filterwarnings('ignore')
S='./'
W=S+'second/A27_work/'
LIST="""c4d_151227_011555 decam-505977-S27 z 10.820 -16.480
c4d_151227_012405 decam-505980-N20 z 10.820 -16.480
c4d_161002_043951 decam-579897-S25 r 13.705 -15.462
c4d_161002_044153 decam-579898-S25 i 13.705 -15.462
c4d_161002_044353 decam-579899-S25 g 13.705 -15.462
c4d_180812_052650 decam-764661-N26 r 17.823 -12.563
c4d_180812_052758 decam-764662-N26 g 17.823 -12.563
c4d_180903_091239 decam-768479-S17 z 17.545 -12.785
c4d_180903_091430 decam-768480-S18 z 17.545 -12.785
c4d_180907_061453 decam-770111-N29 r 17.480 -12.824
c4d_180907_061603 decam-770112-N29 g 17.480 -12.824
c4d_180907_062932 decam-770122-S24 r 17.480 -12.824
c4d_180907_063041 decam-770123-S24 g 17.480 -12.824
c4d_180908_051603 decam-770662-S18 g 17.464 -12.834
c4d_180908_051728 decam-770663-S18 r 17.464 -12.834
c4d_191009_035640 decam-901823-S21 i 18.434 -11.903
c4d_201025_030242 decam-948378-N23 i 19.635 -10.807
c4d_201121_010354 decam-956302-S9 i 19.126 -10.853
c4d_201122_003201 decam-956618-S28 i 19.111 -10.852
c4d_201122_005355 decam-956629-N16 i 19.111 -10.852"""
LIST=[l.split() for l in LIST.splitlines()]
R=8          # half box for fits (pixels)
RF=6.5       # fit radius
COBJ=1.1; COBJE=.3; QC=False   # assumed Gaia colour bp-rp of the object and its uncertainty; square colour term (CFHT only)
OS=4         # oversampling of the star shape

def gaia(chip,ra,dec,r=0.18):
    f=W+chip+'.gaia.csv'
    if not os.path.exists(f):
        q=("SELECT ra,dec,pmra,pmdec,parallax,phot_g_mean_mag AS g,bp_rp,ruwe,ra_error,dec_error,pmra_error,pmdec_error "
           f"FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra:.4f},{dec:.4f},{r}))")
        for k in range(8):
            try:
                t=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),
                    headers={'User-Agent':'astro-research-client/1.0'},timeout=60)
                if t.status_code==200 and t.text.startswith('ra,'): break
            except requests.RequestException: pass
            time.sleep(4+4*k)
        else: raise RuntimeError('Gaia failed')
        open(f,'w').write(t.text); time.sleep(1)
    return Table.read(f,format='csv',fill_values=[('','nan'),('null','nan')])

def carry(g,t):
    """ICRS place at time t with proper motion and annual parallax; unit: deg"""
    dt=t.jyear-2016.0
    f=lambda c:np.nan_to_num(np.ma.filled(np.ma.asarray(g[c],float),np.nan))
    ra,dec=np.radians(f('ra')),np.radians(f('dec'))
    e=get_body_barycentric('earth',t).xyz.to_value('au')
    p=np.clip(f('parallax'),0,None)
    dra=p*(e[0]*np.sin(ra)-e[1]*np.cos(ra))
    dde=p*(e[0]*np.cos(ra)*np.sin(dec)+e[1]*np.sin(ra)*np.sin(dec)-e[2]*np.cos(dec))
    return (f('ra')+(f('pmra')*dt+dra)/3.6e6/np.cos(dec), f('dec')+(f('pmdec')*dt+dde)/3.6e6)

def tan(ra,dec,r0,d0):
    a,d,a0,dd=map(np.radians,(ra,dec,r0,d0)); c=np.sin(dd)*np.sin(d)+np.cos(dd)*np.cos(d)*np.cos(a-a0)
    return (np.degrees(np.cos(d)*np.sin(a-a0)/c)*3600,
            np.degrees((np.cos(dd)*np.sin(d)-np.sin(dd)*np.cos(d)*np.cos(a-a0))/c)*3600)
def untan(x,e,r0,d0):
    x,e=np.radians(np.asarray(x)/3600),np.radians(np.asarray(e)/3600); dd=np.radians(d0)
    den=np.cos(dd)-e*np.sin(dd); a=np.arctan2(x,den)
    return r0+np.degrees(a), np.degrees(np.arctan2((np.sin(dd)+e*np.cos(dd))*np.cos(a),den))

def load(chip):
    with fits.open(S+'img/'+chip+'.image.fits') as h:
        ph=h[0].header.copy(); hh=h[-1].header.copy(); d=h[-1].data.astype(np.float32)
    with fits.open(S+'img/'+chip+'.dq.fits') as h: q=h[-1].data.astype(np.int16)
    bad=(q==1)|(q==3)|(q==4)|(q==5)|(q==6)|(q==8)|~np.isfinite(d)
    d[~np.isfinite(d)]=0
    b=sep.Background(d.copy(order='C'),mask=bad,bw=64,bh=64,fw=3,fh=3)
    return ph,hh,d-b.back(),q,bad,b.rms()

def detect(d,bad,rms,th=1.3,minarea=4):
    k=np.array([[1,2,1],[2,4,2],[1,2,1]],float)
    sep.set_extract_pixstack(2000000)
    return sep.extract(d,th,err=rms,mask=bad,minarea=minarea,filter_kernel=k,deblend_cont=0.002)

class Shape:
    """empirical star shape on a grid OS times finer than the pixels"""
    def __init__(s,grid):
        n=grid.shape[0]; s.ax=(np.arange(n)-n//2)/OS; s.grid=grid
        s.sp=RectBivariateSpline(s.ax,s.ax,grid,kx=3,ky=3)
    def __call__(s,dy,dx): 
        m=s.ax[-1]; return s.sp.ev(np.clip(dy,-m,m),np.clip(dx,-m,m))

def smooth(g):
    from scipy.ndimage import convolve
    # local quadratic smoothing (5x5), as used for effective star shapes
    y,x=np.mgrid[-2:3,-2:3]; A=np.stack([np.ones(25)]+[t.ravel() for t in (x,y,x*x,x*y,y*y)],1)
    k=np.linalg.pinv(A)[0].reshape(5,5); return convolve(g,k,mode='nearest')

def cut(d,x,y,r=R):
    ix,iy=int(round(x)),int(round(y))
    if ix-r<0 or iy-r<0 or ix+r>=d.shape[1] or iy+r>=d.shape[0]: return None
    return slice(iy-r,iy+r+1),slice(ix-r,ix+r+1)

def psffit(d,var,bad,P,x0,y0,free=True,rf=RF,extra=None):
    """least squares of flux, constant, x, y (and of extra neighbours at given places)"""
    s=cut(d,x0,y0)
    if s is None: return None
    yy,xx=np.mgrid[s]; D=d[s]; w=(1/np.sqrt(var[s]))*(~bad[s])*(np.hypot(xx-x0,yy-y0)<=rf)
    ok=w>0
    if ok.sum()<40: return None
    X,Y,DD,ww=xx[ok],yy[ok],D[ok],w[ok]
    pos=[(x0,y0)]+list(extra or [])
    def lin(p):
        q=p.reshape(-1,2); A=np.stack([P(Y-b,X-a) for a,b in q]+[np.ones(len(X))],1)*ww[:,None]
        c,*_=np.linalg.lstsq(A,DD*ww,rcond=None); return c,A@c-DD*ww
    p=np.array(pos,float).ravel()
    if free:
        r=least_squares(lambda p:lin(p)[1],p,method='lm',diff_step=1e-4,max_nfev=60); p=r.x
    c,res=lin(p)
    return dict(x=p[0],y=p[1],f=c[0],bg=c[-1],chi=(res**2).sum()/(ok.sum()-len(p)-len(c)),all=p.reshape(-1,2).tolist(),fl=c[:-1].tolist())

def jointfit(d,var,bad,P,x0,y0,nbs):
    """wide fit: object free, neighbours held at their detected places (free flux)"""
    s=cut(d,x0,y0,R+6) or cut(d,x0,y0); Y,X=np.mgrid[s]; w=np.hypot(X-x0,Y-y0)<RF+2
    for a,b in nbs: w|=np.hypot(X-a,Y-b)<RF-.5
    w&=~bad[s]; Y,X=Y[w],X[w]; D=d[s][w]; W0=1/np.sqrt(var[s][w])
    def lin(p):
        A=np.stack([P(Y-p[1],X-p[0])]+[P(Y-b,X-a) for a,b in nbs]+[np.ones(len(X))],1)*W0[:,None]; q=np.linalg.lstsq(A,D*W0,rcond=None)[0]; return q,A@q-D*W0
    z=least_squares(lambda p:lin(p)[1],[x0,y0],method='lm',diff_step=1e-4); q,e=lin(z.x)
    return dict(x=z.x[0],y=z.x[1],f=q[0],bg=q[-1],chi=(e**2).sum()/(len(X)-len(q)-2),fl=q[:-1].tolist())

def build(d,var,bad,xs,ys,it=5):
    """iterate: average the stars' pixels on the fine grid, then refit places"""
    rad=R+1; n=2*rad*OS+1; g=None; xs,ys=xs.copy(),ys.copy(); P=None
    fl=None
    for k in range(it):
        num=[];pos=[]
        for i,(x,y) in enumerate(zip(xs,ys)):
            s=cut(d,x,y,rad)
            if s is None: continue
            yy,xx=np.mgrid[s]; D=d[s]; b=bad[s]; r=np.hypot(xx-x,yy-y)
            if b[r<5].any(): continue
            if P is None: bg=np.median(D[(r>7)]); f=(D-bg)[r<5.5].sum()
            else:
                t=psffit(d,var,bad,P,x,y,rf=R-.5)
                if t is None or np.hypot(t['x']-x,t['y']-y)>1.0: continue
                xs[i],ys[i]=x,y=t['x'],t['y']; f,bg=t['f'],t['bg']
            if f<=0: continue
            ok=~b; num.append(((D-bg)[ok]/f)); pos.append(np.stack([(yy-y)[ok],(xx-x)[ok],np.full(ok.sum(),f)],1))
        v=np.concatenate(num); q=np.concatenate(pos)
        iy=np.rint(q[:,0]*OS).astype(int)+n//2; ix=np.rint(q[:,1]*OS).astype(int)+n//2
        m=(iy>=0)&(iy<n)&(ix>=0)&(ix<n); idx=iy[m]*n+ix[m]; v=v[m]
        # residual to current grid, clipped mean per cell
        base=np.zeros(len(v)) if P is None else P(q[m,0],q[m,1])
        res=v-base; o=np.argsort(idx); idx,res=idx[o],res[o]
        cells,st=np.unique(idx,return_index=True); out=np.zeros(n*n)
        for c,z in zip(cells,np.split(res,st[1:])):
            me=np.median(z); sg=1.48*np.median(abs(z-me))+1e-9; out[c]=z[abs(z-me)<=2.5*sg+1e-9].mean()
        g=(np.zeros((n,n)) if g is None else g)+out.reshape(n,n)
        g=smooth(g); yy,xx=np.mgrid[:n,:n]/OS-rad; rr=np.hypot(yy,xx)
        g-=np.median(g[rr>rad-.7]); g*=1/(g[rr<rad].sum()/OS**2)
        # keep the shape centred: windowed centroid at 0
        T=Shape(g); w=np.exp(-rr**2/(2*2.**2)); cx=2*(g*w*xx).sum()/(g*w).sum(); cy=2*(g*w*yy).sum()/(g*w).sum()
        g=T.sp(T.ax+np.clip(cy,-.5,.5),T.ax+np.clip(cx,-.5,.5)); P=Shape(g)
    return P,xs,ys,len(num)

def moments(d,x,y,bg,sig,sub=None):
    s=cut(d,x,y); yy,xx=np.mgrid[s]; X,Y=xx-x,yy-y; I=(d[s]-bg if sub is None else sub)*np.exp(-(X**2+Y**2)/(2*sig**2))
    t=I.sum(); a,b,c=(I*X*X).sum()/t,(I*Y*Y).sum()/t,(I*X*Y).sum()/t
    D=np.sqrt(((a-b)/2)**2+c*c); m=(a+b)/2
    return np.sqrt(max(m,1e-3)), np.sqrt(max(m-D,1e-4)/(m+D))

def poly(x,y,o):
    u,v=(x-1023)/2047,(y-2047)/2047
    return np.stack([u**i*v**j for i in range(o+1) for j in range(o+1-i)],-1)
def rfit(A,r,w,clip=3.5):
    ok=np.ones(len(r),bool)
    for _ in range(12):
        c=np.stack([np.linalg.lstsq(A[ok]*w[ok,None],r[ok,k]*w[ok],rcond=None)[0] for k in (0,1)],1)
        z=r-A@c; s=1.48*np.median(abs(z[ok]),axis=0); n=(abs(z)<clip*np.maximum(s,.003)).all(1)
        if (n==ok).all(): break
        ok=n
    return c,ok,z

def prep(chip,gainkey=True):
    ph,hh,d,q,bad,rms=load(chip); hdr=hh.copy(); 
    for k in ('RADESYS','EQUINOX'):
        if k not in hdr and k in ph: hdr[k]=ph[k]
    wcs=WCS(hdr)
    g=hh.get('GAINA',ph.get('GAINA',ph.get('GAIN',4.))) if gainkey else 1.6
    var=rms.astype(float)**2+np.clip(d,0,None)/g
    t0=Time(ph['DATE-OBS'],scale='utc'); tm=t0+TimeDelta(ph['EXPTIME']/2,format='sec')
    return dict(ph=ph,hh=hh,d=d,q=q,bad=bad,rms=rms,wcs=wcs,var=var,gain=g,t0=t0,tm=tm)

def cands(c,ra,dec,det,rad=3.5):
    x,y=c['wcs'].all_world2pix(ra,dec,0); sc=.263
    m=np.hypot(det['x']-x,det['y']-y)*sc<rad
    return float(x),float(y),det[m]


PICK={}
CODES={1:'bad',3:'saturated',4:'bleed',5:'cosmic ray',6:'low weight',7:'one exposure only',8:'streak'}
# choice among detections inside 3 arcsec, header pixel places from the first look (nearest detection unless named)
def measure(im,chip,band,ra0,dec0,verbose=True):
    rng=np.random.default_rng(27); c=prep(chip); d,var,bad,q=c['d'],c['var'],c['bad'],c['q']; H,Wd=d.shape
    det=detect(d,bad,c['rms']); x0,y0,m=cands(c,ra0,dec0,det,3.0); note=[]
    if len(m)==0: x0,y0,m=cands(c,ra0,dec0,detect(d,bad,c['rms'],1.0,3),3.0); note.append('found only at a lower threshold')
    if len(m)==0: raise RuntimeError('nothing found '+chip)
    k=np.argmin(np.hypot(m['x']-x0,m['y']-y0)); o=m[k]
    if PICK and chip in PICK: o=m[np.argmin(np.hypot(m['x']-PICK[chip][0],m['y']-PICK[chip][1]))]
    if len(m)>1: note.append('%d detections within 3 arcsec, nearest taken'%len(m))
    # Gaia
    mid=c['wcs'].all_pix2world([[1023,2047]],0)[0]; g=gaia(chip,*mid); gr,gd=carry(g,c['tm'])
    G=np.array(np.ma.filled(g['g'],99.),float); ruwe=np.array(np.ma.filled(g['ruwe'],99.),float); col=np.array(np.ma.filled(np.ma.asarray(g['bp_rp'],float),np.nan))
    haspm=np.isfinite(np.ma.filled(np.ma.asarray(g['pmra'],float),np.nan))
    gx,gy=c['wcs'].all_world2pix(gr,gd,0)
    dt=cKDTree(np.c_[det['x'],det['y']]); dist,idx=dt.query(np.c_[gx,gy],k=2)
    off=np.c_[det['x'][idx[:,0]]-gx,det['y'][idx[:,0]]-gy]; near=(dist[:,0]<8)&(G<20)
    sh=np.median(off[near],axis=0)
    dist,idx=dt.query(np.c_[gx,gy]+sh,k=1); match=dist<4
    dself=dt.query(np.c_[det['x'][idx%len(det)],det['y'][idx%len(det)]],k=2)[0][:,1]
    sx,sy=det['x'][idx%len(det)],det['y'][idx%len(det)]
    inn=(sx>12)&(sx<Wd-13)&(sy>12)&(sy<H-13); badtree=np.zeros(len(g),bool)
    for i in np.where(match&inn)[0]:
        s=cut(d,sx[i],sy[i],5); badtree[i]=bad[s].any()
    base=match&inn&~badtree&haspm&(ruwe<1.4)
    # stars for the shape
    peak=np.array([d[cut(d,a,b,2)].max() if t else 0 for a,b,t in zip(sx,sy,base)])
    sky=float(np.median(c['rms'])); st=base&(dself>14)&(peak>25*sky)&(peak<25000)
    if st.sum()<25: st=base&(dself>10)&(peak>15*sky)&(peak<30000)
    P,_,_,nst=build(d,var,bad,sx[st],sy[st])
    yy,xx=np.mgrid[-R:R+1,-R:R+1]; pr=P(yy.astype(float),xx.astype(float))
    fw=2*np.sqrt((P.grid>P.grid.max()/2).sum()/OS**2/np.pi); sig=fw/2.355
    # star places with the same shape fit
    rows=[]
    for i in np.where(base&(dself>9)&(peak<28000)&(G<20.9)&np.isfinite(col))[0]:
        t=psffit(d,var,bad,P,sx[i],sy[i])
        if t is None or t['f']<=0 or np.hypot(t['x']-sx[i],t['y']-sy[i])>1.5: continue
        rows.append((i,t['x'],t['y'],t['f'],t['chi']))
    T=np.array(rows); I=T[:,0].astype(int)
    hr,hd=c['wcs'].all_pix2world(T[:,1],T[:,2],0); a0,d0=mid
    X,E=tan(hr,hd,a0,d0); GX,GE=tan(gr[I],gd[I],a0,d0); res=np.c_[GX-X,GE-E]; dc=np.clip(col[I]-COBJ,-1,2); CT=np.c_[dc,dc**2] if QC else dc[:,None]; design=lambda o_:np.c_[poly(T[:,1],T[:,2],o_),CT]; atobj=lambda x,y,o_:np.c_[poly(np.array([x]),np.array([y]),o_),np.zeros((1,CT.shape[1]))]
    f=T[:,3]; sc=.263; npx=4*np.pi*sig**2
    cen=sc*sig*np.sqrt(1/(f*c['gain'])+npx*sky**2/f**2)*1.1       # rough centre error, arcsec
    yr=c['tm'].jyear-2016
    fe=lambda k:np.nan_to_num(np.array(np.ma.filled(np.ma.asarray(g[k],float),1.)))[I]/1e3
    gerr=np.hypot(np.hypot(fe('ra_error'),fe('dec_error'))/1.41,np.hypot(fe('pmra_error'),fe('pmdec_error'))/1.41*yr)
    sg=np.sqrt(cen**2+gerr**2+.008**2); w=1/sg
    cv={}
    for o_ in (1,2,3):
        A=design(o_); fold=rng.permutation(len(T))%10; z=np.zeros_like(res)
        for h in range(10):
            C,_,_=rfit(A[fold!=h],res[fold!=h],w[fold!=h]); z[fold==h]=res[fold==h]-A[fold==h]@C
        cv[o_]=float(np.mean(np.minimum(abs(z*w[:,None]),4)**2))
    order=min(cv,key=lambda k:cv[k]*(1+.01*k)); A=design(order); C,ok,z=rfit(A,res,w)
    grms=1/np.sum(w[ok]**2)*np.sum((z[ok]*w[ok,None])**2,0); grms_u=z[ok].std(0); 
    # check: tie from half of the stars, tested on the other half, G 17 to 20.5
    tst=[]
    for h in range(20):
        half=rng.random(len(T))<.5; C2,_,_=rfit(A[half],res[half],w[half]); u=~half&(G[I]>17)&(G[I]<20.5)&ok
        tst.append(np.median(res[u]-A[u]@C2,axis=0))
    chk=np.mean(tst,0); fa=ok&(G[I]>19.5)&(G[I]<20.9); faint=np.median(z[fa],0) if fa.sum()>4 else np.array([np.nan]*2)
    # object
    t=psffit(d,var,bad,P,o['x'],o['y'])
    # neighbours: search the image with the source taken away
    s=cut(d,t['x'],t['y'],20) or None
    d2=d.copy(); ss=cut(d,t['x'],t['y'],R)
    Y,Xg=np.mgrid[ss]; d2[ss]-=t['f']*P(Y-t['y'],Xg-t['x'])
    x1,x2=max(0,int(t['x'])-30),min(Wd,int(t['x'])+31); y1,y2=max(0,int(t['y'])-30),min(H,int(t['y'])+31)
    sub=lambda a:np.ascontiguousarray(a[y1:y2,x1:x2])
    n2=detect(sub(d2),sub(bad),sub(c['rms']),1.2,4); nd=np.hypot(n2['x']+x1-t['x'],n2['y']+y1-t['y'])
    extra=[];nb=None;nbe=np.zeros(2)
    for j in np.argsort(nd):
        if nd[j]*sc<3 and n2['flux'][j]>0:
            r=float(n2['flux'][j]/t['f']); nb=nb or dict(dist_arcsec=round(float(nd[j]*sc),2),rel_flux=round(r,2),x=float(n2['x'][j]+x1),y=float(n2['y'][j]+y1))
            if nd[j]>.7*fw: extra.append((n2['x'][j]+x1,n2['y'][j]+y1))
    if extra:
        t2=jointfit(d,var,bad,P,t['x'],t['y'],extra[:2]); nbe=np.abs([t2['x']-t['x'],t2['y']-t['y']])/2
        nb['shift_arcsec']=round(float(np.hypot(t2['x']-t['x'],t2['y']-t['y'])*sc),3)
        if np.hypot(t2['x']-t['x'],t2['y']-t['y'])<1.0:
            note.append('neighbour held fixed in a wide joint fit; alone the place was %.3f,%.3f'%(t['x'],t['y'])); t=t2
        else: note.append('joint fit with neighbour moved more than 1 px, single fit kept')
    x,y=t['x'],t['y']
    # planted copies at blank places, same brightness, same photon noise
    cat=cKDTree(np.r_[np.c_[det['x'],det['y']],np.c_[gx,gy]+sh]); B=[];tr=0
    lim=700 if x>12 and x<Wd-13 else 1500
    while len(B)<300 and tr<20000:
        tr+=1; u=x+rng.uniform(-lim,lim); v=y+rng.uniform(-lim,lim)
        if not(14<u<Wd-15 and 14<v<H-15) or cat.query([u,v])[0]<10: continue
        s=cut(d,u,v)
        if bad[s].any(): continue
        Y,Xg=np.mgrid[s]; mod=t['f']*P(Y-v,Xg-u); mod=np.clip(mod,0,None)
        dd=d[s]+rng.poisson(mod*c['gain'])/c['gain']; vv=var[s]+mod/c['gain']
        z0=psffit(d,var,bad,P,u,v,free=False)
        big=np.zeros((1,));  # fit on the small stamp
        off0=(s[1].start,s[0].start)
        pt=psffit(dd,vv,np.zeros(dd.shape,bool),P,u-off0[0],v-off0[1])
        if pt is None: continue
        mo=moments(dd,u-off0[0],v-off0[1],pt['bg'],sig) if pt else (np.nan,)*2
        wc=sep.winpos(dd-pt['bg'],[u-off0[0]],[v-off0[1]],[sig])
        B.append((pt['x']+off0[0]-u,pt['y']+off0[1]-v,pt['f'],z0['f'],*mo,wc[0][0]+off0[0]-u,wc[1][0]+off0[1]-v))
    B=np.array(B); mad=lambda a:1.483*np.median(abs(a-np.median(a)))
    ex,ey=mad(B[:,0]),mad(B[:,1]); sn=t['f']/mad(B[:,3]); fail=np.mean(np.hypot(B[:,0],B[:,1])>1.5)
    ms=moments(None or d,x,y,t['bg'],sig); mp=moments(np.zeros_like(d),x,y,0,sig,sub=P(*(np.mgrid[cut(d,x,y)]-np.array([y,x])[:,None,None])))
    wr=ms[0]/mp[0]; wr_e=mad(B[:,4])/mp[0]
    wx,wy,_=sep.winpos(d-t['bg'],[x],[y],[sig]); wd=np.array([wx[0]-x,wy[0]-y])
    ws=sep.winpos(d,T[ok,1],T[ok,2],[sig]*ok.sum()); wbias=np.median(np.c_[ws[0]-T[ok,1],ws[1]-T[ok,2]],0)
    # sky place
    hr,hd=c['wcs'].all_pix2world(x,y,0); a,e=tan(hr,hd,a0,d0); po=atobj(x,y,order)
    cor=(po@C)[0]; ra,dec=untan(a+cor[0],e+cor[1],a0,d0)
    bo=[]
    gi=np.where(ok)[0]
    for h in range(200):
        b=rng.choice(gi,len(gi)); bo.append((atobj(x,y,order)@np.linalg.lstsq(A[b]*w[b,None],res[b]*w[b,None],rcond=None)[0])[0])
    tie=np.std(bo,0)
    # local residual: brighter stars near the object
    br=np.where(ok&(sg<.03))[0]; dn=np.hypot(T[br,1]-x,T[br,2]-y); ne=br[np.argsort(dn)[:12]]; loc=np.average(z[ne],axis=0,weights=w[ne]**2); loce=1/np.sqrt((w[ne]**2).sum())
    cs=C[-CT.shape[1]]; mc=float(np.average(col[I][ok],weights=w[ok]**2))
    J=np.array([tan(*c['wcs'].all_pix2world(x+a_,y+b_,0),a0,d0) for a_,b_ in((1,0),(0,1))])-np.array([a,e]); 
    era,ede=np.sqrt((J[0,0]*ex)**2+(J[1,0]*ey)**2),np.sqrt((J[0,1]*ex)**2+(J[1,1]*ey)**2); cs=np.array(cs)
    nbp=np.hypot(J[0]*nbe[0],J[1]*nbe[1]); colp=abs(cs)*COBJE; floor=.006
    rra,rde=np.sqrt(era**2+tie[0]**2+colp[0]**2+nbp[0]**2+floor**2),np.sqrt(ede**2+tie[1]**2+colp[1]**2+nbp[1]**2+floor**2)
    fl=[]
    Y,Xg=np.mgrid[max(0,int(y)-5):min(H,int(y)+7),max(0,int(x)-5):min(Wd,int(x)+7)]; rr=np.hypot(Y-y,Xg-x)
    for code in np.unique(q[Y,Xg][rr<=4]):
        if code: fl.append(dict(code=int(code),meaning=CODES.get(int(code),'?'),n=int(((q[Y,Xg]==code)&(rr<=4)).sum()),nearest_px=round(float(rr[q[Y,Xg]==code].min()),2)))
    ph=c['ph']; op=Time(ph['OPENSHUT'],scale='utc') if 'OPENSHUT' in ph else None
    tc=dict(openshut_minus_dateobs_s=round((op-c['t0']).sec,3) if op else None, mjdend_minus_dateobs_minus_exptime_s=round((Time(ph['MJD-END'],format='mjd',scale='utc')-c['t0']).sec-ph['EXPTIME'],3))
    out=dict(image=im,chip=chip,band=band,utc_mid=c['tm'].isot,exptime=ph['EXPTIME'],time_check=tc,ra_deg=round(float(ra),7),dec_deg=round(float(dec),7),rms_ra=round(float(rra),4),rms_dec=round(float(rde),4),
      err_parts=dict(centroid=[round(float(v),4) for v in(era,ede)],tie_bootstrap=[round(float(v),4) for v in tie],colour_0p3mag=[round(float(v),4) for v in colp],floor=floor,neighbour_half_shift=[round(float(v),4) for v in nbp],plants=len(B),plants_failed=round(float(fail),3)),
      sn=round(float(sn),1),x=round(x,3),y=round(y,3),centroid_err_px=[round(float(ex),3),round(float(ey),3)],n_gaia=int(ok.sum()),n_gaia_tried=len(T),poly_order=order,cv={k:round(v,3) for k,v in cv.items()},gaia_rms_ra=round(float(grms_u[0]),4),gaia_rms_dec=round(float(grms_u[1]),4),gaia_wrms=[round(float(np.sqrt(v)),4) for v in grms],
      gaia_check_17_20p5=[round(float(v),4) for v in chk],gaia_check_19p5_20p9=[round(float(v),4) for v in faint],local_resid_12=[round(float(v),4) for v in loc]+[round(float(loce),4)],colour_slope_arcsec_per_mag=[round(float(v),4) for v in cs],mean_star_bp_rp=round(mc,2),assumed_object_bp_rp=COBJ,
      width_ratio=round(float(wr),3),width_ratio_err=round(float(wr_e),3),axis_ratio=round(float(ms[1]),3),axis_ratio_stars=round(float(mp[1]),3),axis_ratio_plants_16_84=[round(float(v),3) for v in np.nanpercentile(B[:,5],[16,84])],star_fwhm_arcsec=round(fw*sc,2),n_shape_stars=int(nst),chi2=round(float(t['chi']),2),
      winpos_minus_fit_px=[round(float(v),3) for v in wd-wbias],winpos_plant_scatter_px=[round(float(mad(B[:,6]-B[:,0])),3),round(float(mad(B[:,7]-B[:,1])),3)],flags=fl,edge_px=round(float(min(x,y,Wd-1-x,H-1-y)),1),neighbour=nb,note='; '.join(note))
    return out

def run(sub,tag):
    for l in sub:
        t=time.time()
        try: r=measure(l[0],l[1],l[2],float(l[3]),float(l[4]))
        except Exception as e:
            import traceback; traceback.print_exc(); continue
        json.dump(r,open(W+l[1]+'.res.json','w'),indent=1); print(l[1],l[2],r['ra_deg'],r['dec_deg'],r['rms_ra'],r['rms_dec'],'sn',r['sn'],'n',r['n_gaia'],r['poly_order'],r['gaia_rms_ra'],r['gaia_rms_dec'],'chk',r['gaia_check_17_20p5'],'w',r['width_ratio'],r['width_ratio_err'],'q',r['axis_ratio'],r['axis_ratio_plants_16_84'],'chi',r['chi2'],'win',r['winpos_minus_fit_px'],r['winpos_plant_scatter_px'],'nb',r['neighbour'],'loc',r['local_resid_12'],'fl',len(r['flags']),r['note'],'%.0fs'%(time.time()-t),flush=True)

def collect():
    pos=[json.load(open(W+n+'.res.json')) for n in [l[1] for l in LIST]+['cfht_216563%d'%i for i in (4,5,6)] if os.path.exists(W+n+'.res.json')]
    json.dump(dict(object='A27',method='Gaia DR3 at epoch (proper motion, parallax); header TPV plus polynomial and a linear colour term from Gaia stars, evaluated at an assumed object colour bp-rp 1.1 +- 0.3; empirical star shape on a 4x grid built from the chip\'s own stars, least-squares fit; windowed centroid as cross-check; errors from planted copies at blank places. Positions ICRS, topocentric as seen.',positions=pos),open(S+'second/A27.json','w'),indent=1); print(len(pos),'written')

if __name__=='__main__':
    if sys.argv[1]=='collect': collect()
    elif sys.argv[1]=='measure': run([l for l in LIST if l[1] in sys.argv[2:]] if not sys.argv[2].isdigit() else LIST[int(sys.argv[2])::2],'')
