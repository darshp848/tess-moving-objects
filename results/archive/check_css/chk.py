#!/usr/bin/env python3
"""Independent check of moving objects in G96 cutouts. See METHOD.md. One process."""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import sys, json, csv, time, hashlib, warnings, glob
import threading
from concurrent.futures import ThreadPoolExecutor
import numpy as np, requests, sep
from scipy import ndimage as ndi, optimize as opt
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
warnings.filterwarnings("ignore")
REPO="/home/user/tess-moving-objects/results/archive/"
OUT=REPO+"check_css/"
WK="/tmp/claude-0/s/710951617327/scratchpad/check_css/"
os.makedirs(WK+"dl",exist_ok=True)
S=requests.Session(); S.headers["User-Agent"]="python-requests"
PIX=1.52; GRID=0.76; NG=700   # reference grid: 700*0.76 = 532"
SAT=40000.; QS=20
V2=bool(os.environ.get("CHK_V2"))  # variant: reference holes filled with the median, wider kernel in bad seeing
RCIRC={"s17":1.0,"p4":1.25}

SEM=threading.Semaphore(2)  # at most 2 requests at a time
CFG=dict(gmin=14.5,gmax=18.5,gast=17.5,gpsf=17.8,gzp=18.2,win=1.3,R=7,RF=6,bw=48,bw2=32,edge=12,K=3,sub=1.0,iso=9.)
def set_bok():
    global PIX,GRID,NG,g1,GX,GY
    PIX=0.906; GRID=0.45; NG=1200; g1=(np.arange(NG)-NG/2+.5)*GRID; GX,GY=np.meshgrid(g1,g1)
    CFG.update(gmin=16.,gmax=20.5,gast=19.5,gpsf=19.5,gzp=20.,win=1.3,R=8,RF=6,bw=64,bw2=48,edge=14,K=4,sub=0.3,iso=6.)
def get(url,params,path,tries=4):
    if os.path.exists(path) and os.path.getsize(path)>0: return path
    for t in range(tries):
        try:
            with SEM:
                if os.path.exists(path) and os.path.getsize(path)>0: return path
                r=S.get(url,params=params,timeout=60)
            if r.status_code==200 and len(r.content)>5000:
                q=f"{path}.{threading.get_ident()}.tmp"; open(q,"wb").write(r.content); os.replace(q,path); return path
            err=f"{r.status_code} {len(r.content)}"
        except Exception as e: err=str(e)[:80]
        time.sleep(3*(t+1))
    print("  FAIL",os.path.basename(path),err,flush=True); return None

def cut(im,ra,dec):
    h=hashlib.md5(im["cutout"].encode()).hexdigest()[:12]
    p=f"{WK}dl/{h}_{ra:.4f}_{dec:.4f}.fits"
    return get(im["cutout"],dict(ra=f"{ra:.6f}",dec=f"{dec:.6f}",size="10.00arcmin",format="fits"),p)

def gaia(ra,dec):
    p=f"{WK}dl/gaia_{ra:.4f}_{dec:.4f}.tsv"
    u="https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
    q=f"{u}?-source=I/355/gaiadr3&-c={ra:.5f}{dec:+.5f}&-c.rm=9&-out=RA_ICRS,DE_ICRS,pmRA,pmDE,Gmag&-out.max=50000&Gmag=%3C21"
    if not get(q,None,p): return None
    a=[]
    for l in open(p):
        w=l.rstrip("\n").split("\t")
        if len(w)<5: continue
        try: a.append([float(w[0]),float(w[1]),float(w[2] or 0) if w[2].strip() else 0,float(w[3] or 0) if w[3].strip() else 0,float(w[4])])
        except ValueError: continue
    return np.array(a)

def tan(ra,dec,ra0,dec0):
    r=np.radians; a,d,a0,d0=r(ra),r(dec),r(ra0),r(dec0)
    c=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a-a0)
    return np.degrees(np.cos(d)*np.sin(a-a0)/c)*3600,np.degrees((np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(a-a0))/c)*3600
def itan(x,y,ra0,dec0):
    x=np.radians(np.asarray(x)/3600.); y=np.radians(np.asarray(y)/3600.); d0=np.radians(dec0)
    r=np.hypot(x,y); c=np.arctan(r); s=np.where(r>0,np.sin(c)/np.where(r>0,r,1),1.)
    d=np.arcsin(np.cos(c)*np.sin(d0)+y*s*np.cos(d0))
    a=np.radians(ra0)+np.arctan2(x*s*1.0,np.cos(d0)*np.cos(c)-y*s*np.sin(d0))
    return np.degrees(a),np.degrees(d)

def moffat(dx,dy,p):
    # p: a,b (widths), th, beta ; unit sum
    a,b,th,be=p; c,s=np.cos(th),np.sin(th)
    u=(c*dx+s*dy)/a; v=(-s*dx+c*dy)/b
    return (be-1)/(np.pi*abs(a*b))*(1+u*u+v*v)**(-be)

class Img: pass
def load(im,ra0,dec0,gs,implant=None):
    """read, tie to Gaia, star shape, zero point. Pixel = affine(header wcs pixel)"""
    p=cut(im,ra0,dec0)
    if not p: return None
    try: h=fits.open(p)[0]; d=h.data.astype(np.float64)
    except Exception as e: print("  bad file",e); return None
    if min(d.shape)<200: print("  small",d.shape); return None
    o=Img(); o.im=im; w=WCS(h.header); o.gain=float(h.header.get("GAIN",3.1)); o.shape=d.shape
    ny,nx=d.shape
    bad=(d>SAT)|(d<=0)|~np.isfinite(d)
    o.nzero=int((d<=0).sum())
    bad=ndi.binary_dilation(bad,iterations=2)
    try: bk=sep.Background(d,mask=bad,bw=CFG["bw"],bh=CFG["bw"])
    except Exception as e: print("  bkg",e); return None
    d=d-bk.back(); sky=bk.globalrms; o.sky=sky; o.bad=bad
    # sky plane (arcsec) -> pixel through header WCS, linearised with a 2nd-order polynomial
    g=np.linspace(-290,290,15); X,Y=np.meshgrid(g,g); X=X.ravel();Y=Y.ravel()
    r,de=itan(X,Y,ra0,dec0); px,py=w.all_world2pix(r,de,0)
    A=lambda x,y: np.stack([np.ones_like(x),x,y,x*x,x*y,y*y,x**3,x*x*y,x*y*y,y**3],-1)
    cx,_,_,_=np.linalg.lstsq(A(X/300,Y/300),px,rcond=None); cy,_,_,_=np.linalg.lstsq(A(X/300,Y/300),py,rcond=None)
    o.wfit=max(np.abs(A(X/300,Y/300)@cx-px).max(),np.abs(A(X/300,Y/300)@cy-py).max())
    yr=(im["jd_mid"]-2457389.0)/365.25
    sr=gs[:,0]+gs[:,2]*yr/3.6e6/np.cos(np.radians(gs[:,1])); sd=gs[:,1]+gs[:,3]*yr/3.6e6
    sx,sy=tan(sr,sd,ra0,dec0); G=gs[:,4]
    q0=A(sx/300,sy/300); gx,gy=q0@cx,q0@cy
    iso=np.ones(len(G),bool)
    dd=np.hypot(sx[:,None]-sx[None],sy[:,None]-sy[None]); np.fill_diagonal(dd,99)
    iso=~((dd<CFG["iso"])&(G[None]<G[:,None]+3)).any(1)
    M=np.array([[0,1.,0],[0,0,1.]])  # correction: x' = m0+m1 x+m2 y
    fx,fy=gx.copy(),gy.copy()
    ed=CFG["edge"]; sel=iso&(G>CFG["gmin"])&(G<CFG["gmax"])&(fx>ed)&(fx<nx-ed-1)&(fy>ed)&(fy<ny-ed-1)
    i=np.where(sel)[0]
    i=i[[not bad[int(fy[k])-4:int(fy[k])+5,int(fx[k])-4:int(fx[k])+5].any() for k in i]]
    if len(i)<8: print("  few stars",len(i)); return None
    # rough offset first: median of brightest-star centroids in wide window
    ox=oy=0.
    for it in range(4):
        cxs,cys,fl=sep.winpos(d,fx[i],fy[i],CFG["win"])
        ex,ey=cxs-fx[i],cys-fy[i]; ok=np.hypot(ex-np.median(ex),ey-np.median(ey))<1.5
        for _ in range(6):
            B=np.stack([np.ones(ok.sum()),gx[i][ok]-nx/2,gy[i][ok]-ny/2],-1)
            a1=np.linalg.lstsq(B,cxs[ok],rcond=None)[0]; a2=np.linalg.lstsq(B,cys[ok],rcond=None)[0]
            Bf=np.stack([np.ones(len(i)),gx[i]-nx/2,gy[i]-ny/2],-1)
            rx,ry=cxs-Bf@a1,cys-Bf@a2; s=np.hypot(rx[ok],ry[ok]).std()+np.median(np.hypot(rx[ok],ry[ok]))
            ok2=np.hypot(rx,ry)<max(3*np.sqrt((rx[ok]**2+ry[ok]**2).mean()/2),0.05)
            if (ok2==ok).all() or ok2.sum()<6: break
            ok=ok2
        Bf=np.stack([np.ones(len(G)),gx-nx/2,gy-ny/2],-1); nfx,nfy=Bf@a1,Bf@a2
        ch=np.abs(nfx-fx)[i].max(); fx,fy=nfx,nfy
        if ch<0.01: break
    br=ok&(G[i]<CFG["gast"])
    o.shift=[float(np.median(fx-gx)*PIX),float(np.median(fy-gy)*PIX)]
    o.ast_rms=float(np.sqrt((rx[br]**2+ry[br]**2).mean()/2)*PIX) if br.sum()>3 else None; o.nast=int(ok.sum())
    def topix(x,y):
        q=A(np.asarray(x,float)/300,np.asarray(y,float)/300); a,b=q@cx,q@cy
        B=np.stack([np.ones_like(a),a-nx/2,b-ny/2],-1); return B@a1,B@a2
    o.topix=topix
    # star shape from isolated stars
    j=i[ok&(G[i]<CFG["gpsf"])]; j=j[np.argsort(G[j])][:35]
    st=[];R=CFG["R"]
    for k in j:
        x0,y0=int(round(fx[k])),int(round(fy[k]))
        st.append((d[y0-R:y0+R+1,x0-R:x0+R+1],x0-fx[k],y0-fy[k]))
    st=[s for s in st if s[0].shape==(2*R+1,2*R+1)]
    yy,xx=np.mgrid[-R:R+1,-R:R+1]
    def res(p,full=False):
        q=(abs(p[0])+.3,abs(p[1])+.3,p[2],1.5+abs(p[3])); out=[];ff=[]
        for s,ax,ay in st:
            m=moffat(xx+ax,yy+ay,q); v=sky**2+np.clip(s,0,None)/o.gain+(0.03*np.clip(s,0,None))**2
            wt=1/v; a11=(m*m*wt).sum();a12=(m*wt).sum();a22=wt.sum();b1=(m*s*wt).sum();b2=(s*wt).sum()
            de_=a11*a22-a12**2; f=(b1*a22-b2*a12)/de_; c=(a11*b2-a12*b1)/de_
            r_=(s-f*m-c)*np.sqrt(wt); out.append(np.clip(r_,-8,8).ravel()); ff.append(f)
        return (np.array(ff) if full else np.concatenate(out))
    r_=opt.least_squares(res,[1.2,1.2,0.3,1.3],max_nfev=40)
    p=r_.x; o.psf=(abs(p[0])+.3,abs(p[1])+.3,p[2],1.5+abs(p[3]))
    o.fwhm=float(2*np.sqrt(o.psf[0]*o.psf[1])*np.sqrt(2**(1/o.psf[3])-1)*PIX)
    o.chi=float(np.sqrt((r_.fun**2).mean()))
    # zero point
    k=i[ok&(G[i]<CFG["gzp"])]; f,_,_=fluxat(d,np.ones_like(d)/sky**2,o.psf,fx[k],fy[k])
    z=G[k][f>0]+2.5*np.log10(f[f>0])
    for _ in range(5): z=z[np.abs(z-np.median(z))<max(3*1.48*np.median(np.abs(z-np.median(z))),0.03)]
    o.zp=float(np.median(z)); o.zps=float(1.48*np.median(np.abs(z-np.median(z)))); o.nzp=len(z)
    o.d=d; o.star=(sx,sy,G)
    o.lim=float(o.zp-2.5*np.log10(5*sky*np.sqrt(4*np.pi)*(o.fwhm/PIX/2.355)))
    return o

def fluxat(D,W,psf,x,y,R=None):
    R=R or CFG["RF"]
    """weighted fit of the star shape at given pixel places; returns flux, sigma, frac"""
    x=np.atleast_1d(np.asarray(x,float)); y=np.atleast_1d(np.asarray(y,float)); ny,nx=D.shape
    xi=np.round(x).astype(int); yi=np.round(y).astype(int)
    o=np.arange(-R,R+1); OY,OX=np.meshgrid(o,o,indexing="ij"); OY=OY.ravel();OX=OX.ravel()
    f=np.full(len(x),np.nan); s=np.full(len(x),np.nan); fr=np.zeros(len(x))
    for a in range(0,len(x),20000):
        sl=slice(a,a+20000)
        PX=xi[sl,None]+OX; PY=yi[sl,None]+OY
        ok=(PX>=0)&(PX<nx)&(PY>=0)&(PY<ny); cx_=np.clip(PX,0,nx-1); cy_=np.clip(PY,0,ny-1)
        m=moffat(PX-x[sl,None],PY-y[sl,None],psf); w=W[cy_,cx_]*ok; dd=D[cy_,cx_]
        den=(m*m*w).sum(1); num=(m*dd*w).sum(1)
        with np.errstate(all="ignore"): f[sl]=num/den; s[sl]=1/np.sqrt(den)
        fr[sl]=(m*(w>0)).sum(1)
    return f,s,fr

g1=(np.arange(NG)-NG/2+.5)*GRID; GX,GY=np.meshgrid(g1,g1)
def togrid(o,zp0=25.):
    if hasattr(o,"_g"): return o._g
    px,py=o.topix(GX.ravel(),GY.ravel())
    v=ndi.map_coordinates(o.d,[py,px],order=3,mode="constant",cval=np.nan).reshape(NG,NG)
    b=ndi.map_coordinates(o.bad.astype(np.float32),[py,px],order=1,mode="constant",cval=1.).reshape(NG,NG)>0.01
    sc=10**(0.4*(zp0-o.zp)); v=v*sc; v[b]=np.nan
    o._g=(v.astype(np.float32),o.sky*sc); return o._g
def reference(objs):
    V=[];s=[]
    for o in objs:
        v,q=togrid(o); V.append(v); s.append(q)
    V=np.array(V); s=np.array(s)
    med=np.nanmedian(V,0); 
    sg=s[:,None,None]
    keep=np.isfinite(V)&(np.abs(V-med)<4*sg+0.25*np.abs(med)+0.0)
    w=keep/sg**2; W=w.sum(0)
    R=np.where(keep,V,0); R=(R*w).sum(0)/np.where(W>0,W,1); n=keep.sum(0)
    h=n<max(2,len(objs)//4)
    if V2: R[h]=med[h]; W=np.where(h&np.isfinite(med),1/np.nansum(1/s**2)**-1,W)
    else: R[h]=np.nan
    return R,1/np.sqrt(np.where(W>0,W,np.nan))
def subtract(o,R,Rs,zp0=25.,K=None):
    K=K or CFG["K"]
    """R on sky grid -> pixels of o, kernel fit, difference"""
    if V2 and o.fwhm>2.8: K=5
    ny,nx=o.shape
    # inverse mapping pixel -> sky by polynomial fit
    if not hasattr(o,"inv"):
        px,py=o.topix(GX[::QS,::QS].ravel(),GY[::QS,::QS].ravel()); X=GX[::QS,::QS].ravel(); Y=GY[::QS,::QS].ravel()
        A=lambda x,y: np.stack([np.ones_like(x),x,y,x*x,x*y,y*y,x**3,x*x*y,x*y*y,y**3],-1)
        u=(px-nx/2)/200;v=(py-ny/2)/200
        ax=np.linalg.lstsq(A(u,v),X,rcond=None)[0]; ay=np.linalg.lstsq(A(u,v),Y,rcond=None)[0]
        yy,xx=np.mgrid[0:ny,0:nx]; q=A((xx.ravel()-nx/2)/200,(yy.ravel()-ny/2)/200)
        o.inv=(q@ax,q@ay)
    sx,sy=o.inv; ix=(sx-g1[0])/GRID; iy=(sy-g1[0])/GRID
    nan=~np.isfinite(R); R0=np.where(nan,0,R)
    r=ndi.map_coordinates(R0,[iy,ix],order=3,mode="constant",cval=0).reshape(ny,nx)*10**(-0.4*(zp0-o.zp))
    rb=ndi.map_coordinates(nan.astype(np.float32),[iy,ix],order=1,mode="constant",cval=1.).reshape(ny,nx)>0.01
    bad=o.bad|rb; badk=ndi.binary_dilation(rb|o.bad,iterations=K)
    var=o.sky**2+np.clip(r,0,None)/o.gain+(0.03*np.clip(r,0,None))**2
    ok=~badk; ok[:K]=ok[-K:]=False; ok[:,:K]=ok[:,-K:]=False
    if CFG["sub"]<1: ok&=ndi.binary_dilation(r>4*o.sky,iterations=6)|(np.random.default_rng(3).random(r.shape)<CFG["sub"])
    yy,xx=np.mgrid[0:ny,0:nx]; cols=[]
    for j in range(-K,K+1):
        for i in range(-K,K+1): cols.append((j,i))
    ex=[np.ones_like(r)*o.sky,(xx/nx-.5)*o.sky,(yy/ny-.5)*o.sky]; sh_=lambda c: np.roll(np.roll(r,c[0],0),c[1],1)
    C=np.stack([sh_(c)[ok] for c in cols]+[e[ok] for e in ex],1)
    for it in range(2):
        w=1/np.sqrt(var[ok])
        if it: w=w*(np.abs(rs)<5)
        Cw=C*w[:,None]; N=Cw.T@Cw; b=Cw.T@(o.d[ok]*w)
        N[np.diag_indices(len(N))]*=1+1e-6
        k=np.linalg.solve(N,b); rs=(o.d[ok]-C@k)/np.sqrt(var[ok])
    mod=sum(kk*sh_(c) for kk,c in zip(k,cols))+sum(kk*e for kk,e in zip(k[len(cols):],ex))
    D=o.d-mod; o.ksum=float(k[:(2*K+1)**2].sum())
    rn=ndi.map_coordinates(np.where(np.isfinite(Rs),Rs,0),[iy,ix],order=1,mode="nearest").reshape(ny,nx)*10**(-0.4*(zp0-o.zp))
    m=np.clip(mod,0,None); m[m<2*o.sky]*=0.5
    var=o.sky**2+(0.6*rn)**2+m/o.gain+(0.03*m)**2
    msk=badk|(m>30*o.sky)
    try: bk=sep.Background(np.where(badk,0,D),mask=msk,bw=CFG["bw2"],bh=CFG["bw2"],fw=3,fh=3); D=D-bk.back()
    except Exception: pass
    W=np.where(badk,0,1/var); o.D=D; o.W=W
    o.res=float(1.48*np.median(np.abs(D[~msk]))/o.sky)
    return o

def measure(objs,places,off,zp0=25.):
    """objs with D,W; places [(x,y)] sky arcsec per image; off (n,2). Combined flux at zp 25."""
    num=0;den=0;F=[];E=[]
    for o,(x,y) in zip(objs,places):
        px,py=o.topix(x+off[:,0],y+off[:,1]); f,s,fr=fluxat(o.D,o.W,o.psf,px,py)
        sc=10**(0.4*(zp0-o.zp)); f=f*sc;s=s*sc; g=np.isfinite(f)&(fr>0.7)
        f=np.where(g,f,0); iv=np.where(g,1/np.where(g,s,1)**2,0)
        num=num+f*iv; den=den+iv; F.append(np.where(g,f,np.nan)); E.append(np.where(g,s,np.nan))
    with np.errstate(all="ignore"): return num/den,1/np.sqrt(den),np.array(F),np.array(E)

def starok(x,y,star):
    sx,sy,G=star; d=np.hypot(np.asarray(x)[:,None]-sx,np.asarray(y)[:,None]-sy)
    lim=np.select([G<13,G<15,G<18],[40.,20.,8.],4.); return ~(d<lim).any(1)
def shifts():
    a=np.arange(-102,103,6.); X,Y=np.meshgrid(a,a); r=np.hypot(X,Y); k=(r>=20)&(r<=100)
    return np.stack([X[k],Y[k]],-1)
def circ(R):
    a=np.arange(-R,R+.01,.25); X,Y=np.meshgrid(a,a); k=np.hypot(X,Y)<=R+1e-6; return np.stack([X[k],Y[k]],-1)
def rob(v):
    v=v[np.isfinite(v)]; a,b=np.percentile(v,[15.87,84.13]); return (b-a)/2

def nights(obj):
    J=json.load(open(REPO+f"{obj}_catch.json")); P=[r for r in csv.DictReader(open(REPO+f"{obj}_css_places.csv")) if r["source"]=="catalina_lemmon"]
    im=[i for i in J["images"] if i["source"]=="catalina_lemmon"]; out={}
    for r in P:
        L=[i for i in im if i["utc"][:10]==r["night"]]
        out[r["night"]]=dict(row=r,ims=sorted(L,key=lambda i:i["jd_mid"]))
    return out
def states(obj):
    s={}
    for f in glob.glob(REPO+f"cssok_{obj}_*.json"):
        try:
            for e in json.load(open(f)): s[e["night"]]=e["state"]
        except Exception: pass
    return s

def prepare(obj,night,N,maxref=6,ra0=None,dec0=None):
    n=N[night]; r=n["row"]; 
    if ra0 is None: ra0=float(r["ra_deg"]); dec0=float(r["dec_deg"])
    fld=r["field"]; refs=[]
    for k,m in N.items():
        if k==night or m["row"]["field"]!=fld or not m["ims"]: continue
        x,y=tan(np.array([i["ra"] for i in m["ims"]]),np.array([i["dec"] for i in m["ims"]]),ra0,dec0)
        if np.hypot(x,y).min()<25+0: continue
        refs.append(k)
    t0=n["ims"][0]["jd_mid"]; refs=sorted(refs,key=lambda k:abs(N[k]["ims"][0]["jd_mid"]-t0))[:maxref]
    jobs=[(i,k) for k in [night]+refs for i in N[k]["ims"][:8]]
    with ThreadPoolExecutor(2) as ex: list(ex.map(lambda a:cut(a[0],ra0,dec0),jobs))
    gs=gaia(ra0,dec0)
    return ra0,dec0,refs,jobs,gs
