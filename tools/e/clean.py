"""Worker E star subtraction. cube.f4 (t,y,x) -> two matched-filter maps per bin on a tangent-plane grid.
usage: clean.py DIR [inject.json]
N = conv(P, f w) / sqrt(Dref), D = conv(P^2, w) / Dref (int16, scaled). Stack S/N = sum N / sqrt(sum D)."""
import sys,json,time,os
import numpy as np, warnings
from numba import njit,prange
from scipy.ndimage import map_coordinates
from astropy.io import fits
from astropy.wcs import WCS
from concurrent.futures import ProcessPoolExecutor
warnings.filterwarnings('ignore')
DIR=sys.argv[1]; NY=NX=2048; ROWS=tuple(map(int,os.environ.get('ROWS','0,2048').split(',')))   # clean only these CCD rows (whole blocks of 128)
TILES=None if 'TILES' not in os.environ else {tuple(map(int,q.split('_'))) for q in os.environ['TILES'].split(';')}   # clean only these 128 px tiles (y0_x0)
NPC=8; SN=400.; SD=1000.; CLIP=8.
meta=json.load(open(DIR+'/bins.json')); T=np.array([b['t'] for b in meta['bins']]); NT=len(T)
raw=np.memmap(DIR+'/cube.f4','f4','r',shape=(NT,NY,NX))
INJ=json.load(open(sys.argv[2])) if len(sys.argv)>2 else None
TAG='_inj' if INJ else ''
def wcs():
    h=fits.Header.fromtextfile(DIR+'/wcs.hdr'); h['CRPIX1']-=44; return WCS(h).celestial   # in the header, so that SIP moves too
def grid():
    """tangent-plane grid: pixel (i,j) of the plane <-> CCD pixel. Scale 21 arcsec."""
    w=wcs(); ra,de=w.all_pix2world([[1023.5,1023.5]],0)[0]
    g=WCS(naxis=2); g.wcs.ctype=['RA---TAN','DEC--TAN']; g.wcs.crval=[ra,de]; g.wcs.cdelt=[-21/3600,21/3600]; g.wcs.crpix=[1124.5,1124.5]
    # rotate so that the plane is roughly aligned with the CCD
    p=g.all_world2pix(w.all_pix2world([[1023.5,1023.5],[1523.5,1023.5]],0),0)-1123.5; th=np.arctan2(p[1,1],p[1,0])
    y0=w.all_world2pix(g.all_pix2world([[1123.5-500*np.sin(th),1123.5+500*np.cos(th)]],0),0)[0,1]
    s=1. if y0>1023.5 else -1.
    R=np.array([[np.cos(th),-s*np.sin(th)],[np.sin(th),s*np.cos(th)]]); g.wcs.pc=R
    g.wcs.set(); return w,g
NG=2248
@njit(cache=True)
def medblocks(a,ed):
    nt,ny,nx=a.shape; nb=len(ed); o=np.empty((nb,ny,nx),np.float32)
    for y in range(ny):
        for x in range(nx):
            for b in range(nb): o[b,y,x]=np.nanmedian(a[ed[b,0]:ed[b,1],y,x])
    return o
def orbits():
    g=np.where(np.diff(T)>0.5)[0]+1; return list(zip(np.r_[0,g],np.r_[g,NT]))
def windows(width=float(os.environ.get('WIN','3.5')),step=0.5):   # days; use WIN=9 for tracks slower than 6 px/day
    ed=[];tc=[];orb=[]
    for k,(a,b) in enumerate(orbits()):
        if b-a<12: continue
        n=max(2,int(round((T[b-1]-T[a])/step))+1)
        for c in np.linspace(T[a],T[b-1],n):
            i,j=np.searchsorted(T,[max(c-width/2,T[a]),min(c+width/2,T[b-1])]); j=max(j,i+8); ed.append((i,min(j,b))); tc.append(T[i:min(j,b)].mean()); orb.append(k)
    return np.array(ed),np.array(tc),np.array(orb)
def bkg(k):
    d=raw[k]-REF; q=np.where(BAD,np.nan,d).reshape(64,32,64,32).transpose(0,2,1,3).reshape(64,64,-1)
    m=np.nanmedian(q,2); m=np.where(np.isfinite(m),m,np.nanmedian(m))
    yy=(np.arange(NY)-15.5)/32
    return m.astype('f4')
def upsample(m,y0,y1):
    yy=np.clip((np.arange(y0,y1)-15.5)/32,0,63); xx=np.clip((np.arange(NX)-15.5)/32,0,63)
    i=np.minimum(yy.astype(int),62); f=(yy-i)[:,None]; r=m[i]*(1-f)+m[i+1]*f
    j=np.minimum(xx.astype(int),62); h=xx-j; return (r[:,j]*(1-h)+r[:,j+1]*h).astype('f4')
def block(y0):
    """clean the needed 128 x 128 px tiles of 128 rows, one at a time (about 0.4 GB); writes f*w and w"""
    A=np.memmap(DIR+f'/fw{TAG}.f2','f2','r+',shape=(NT,NY,NX)); B=np.memmap(DIR+f'/ww{TAG}.f2','f2','r+',shape=(NT,NY,NX))
    for x0 in range(0,NX,128):
        if TILES is None or (y0,x0) in TILES: A[:,y0:y0+128,x0:x0+128],B[:,y0:y0+128,x0:x0+128]=one(y0,x0)
    return y0
def one(y0,x0):
    y1,x1=y0+128,x0+128; a=np.array(raw[:,y0:y1,x0:x1])
    if INJ:
        for s in INJ['src']:
            xs=np.array(s['x']);ys=np.array(s['y'])
            for k in np.where((ys>y0-5)&(ys<y1+5)&(xs>x0-5)&(xs<x1+5))[0]:
                iy=np.arange(max(y0,int(ys[k])-4),min(y1,int(ys[k])+6)); ix=np.arange(max(x0,int(xs[k])-4),min(x1,int(xs[k])+6))
                if not (len(iy) and len(ix)): continue
                j=min(k,NT-2); dt=T[j+1]-T[j]; mx,my=((xs[j+1]-xs[j])/dt/48,(ys[j+1]-ys[j])/dt/48) if dt<.1 else (0,0)
                for h in (-.67,0,.67): # smear inside the 1 h bin
                    a[np.ix_([k],iy-y0,ix-x0)]+=(s['flux']/3*np.outer(psf1(iy-ys[k]-h*my),psf1(ix-xs[k]-h*mx))).astype('f4')
    for k in range(NT): a[k]-=upsample(BG[k],y0,y1)[:,x0:x1]
    ed,tc,orb=windows(); m=medblocks(a,ed); tr=np.zeros(NT,bool)
    for q in np.unique(orb):
        o=np.where(orb==q)[0]; lo,hi=orbits()[q]; tr[lo:hi]=True
        for k in range(lo,hi):
            j=np.clip(np.searchsorted(tc[o],T[k])-1,0,len(o)-2); u=np.clip((T[k]-tc[o[j]])/(tc[o[j+1]]-tc[o[j]]),0,1)
            a[k]-=m[o[j]]*(1-u)+m[o[j+1]]*u
    a[~tr]=np.nan
    s=np.ascontiguousarray(a.reshape(NT,-1).T); ok=np.isfinite(s); s[~ok]=0   # [pixel,time] float32
    mad=lambda q:1.4826*np.median(np.abs(q[:,tr]),1).astype('f4')
    def madt(q): return 1.4826*np.median(np.ascontiguousarray(np.abs(q).T),1).astype('f4')
    sig=mad(s); sig=np.maximum(sig,np.median(sig)*.3)+1e-6
    z=s/sig[:,None]; st=madt(z); st3=np.maximum(st,.3); z=np.clip(z,-6,6)/st3; z[:,~tr]=0
    G=(z.T@z).astype('f8'); v,U=np.linalg.eigh(G); U=U[:,-NPC:]
    A=np.where(tr,1/st3,0)[:,None]*U; Bs=np.where(tr,st3,0)[:,None]*U   # weighted fit, basis in data units
    lim=6*sig[:,None]*np.where(tr,st3,1).astype('f4'); s-=(np.clip(s,-lim,lim)@A.astype('f4'))@Bs.T.astype('f4')
    sig=mad(s); sig=np.maximum(sig,np.median(sig)*.5)+1e-6
    rms=np.sqrt(np.mean(np.clip(s[:,tr]/sig[:,None],-8,8)**2,1)); sig=sig*np.maximum(rms,1)
    st=madt(s/sig[:,None]); st=np.maximum(st,.5); st[~tr]=np.inf
    w=ok/(sig[:,None]*st)**2; w[sig>12*np.median(sig)]=0; w[~np.isfinite(w)]=0
    lim=CLIP*sig[:,None]*np.where(np.isfinite(st),st,1).astype('f4'); s=np.clip(s,-lim,lim)
    return (s*w).T.reshape(NT,128,128),w.T.reshape(NT,128,128)
from math import erf
def psf1(d,s=0.85):
    return np.array([.5*(erf((v+.5)/s/2**.5)-erf((v-.5)/s/2**.5)) for v in np.atleast_1d(d)])
def project(k):
    from scipy.ndimage import correlate1d
    P=psf1(np.arange(-3,4)); A=np.fromfile(DIR+f'/fw{TAG}.f2','f2',NY*NX,offset=2*k*NY*NX).reshape(NY,NX).astype('f4'); B=np.fromfile(DIR+f'/ww{TAG}.f2','f2',NY*NX,offset=2*k*NY*NX).reshape(NY,NX).astype('f4')
    n=correlate1d(correlate1d(A,P,0,mode='constant'),P,1,mode='constant'); d=correlate1d(correlate1d(B,P**2,0,mode='constant'),P**2,1,mode='constant')
    n=map_coordinates(n,MAP,order=3,cval=0); d=np.maximum(map_coordinates(d,MAP,order=3,cval=0),0)
    if SEL is not None: n_=np.zeros(NG*NG);d_=np.zeros(NG*NG); n_[SEL]=n;d_[SEL]=d; n,d=n_,d_
    d/=DREF; n/=np.sqrt(DREF); r=np.sqrt(np.maximum(d,1e-9)); n=np.clip(n,-CLIP*r,CLIP*r)
    d=np.minimum(d,30); n=np.where(d>1e-3,n,0)
    out=np.memmap(DIR+f'/nd{TAG}.i2','i2','r+',shape=(2,NT,NG,NG)); out[0,k]=np.clip(np.rint(n*SN),-32000,32000).reshape(NG,NG); out[1,k]=np.rint(d*SD).reshape(NG,NG); return k
if __name__=='__main__':
    def free(): return int([l for l in open('/proc/meminfo') if l.startswith('MemAvailable')][0].split()[1])/1e6
    while free()<float(os.environ.get('MINFREE','0')): time.sleep(5)   # wait until other work leaves enough memory (GB)
    t0=time.time(); w,g=grid()
    p=DIR+'/ref.npz'
    if os.path.exists(p): z=np.load(p); REF=z['REF'];BAD=z['BAD']
    else:
        idx=np.linspace(0,NT-1,61).astype(int); REF=np.concatenate([np.nanmedian(np.array([raw[i,y:y+128] for i in idx]),0) for y in range(0,NY,128)]).astype('f4'); 
        BAD=~np.isfinite(REF)|(REF>np.nanpercentile(REF,85)); np.savez(p,REF=REF,BAD=BAD)
    print('reference',round(time.time()-t0),flush=True)
    with ProcessPoolExecutor(int(os.environ.get('WORKERS','4'))) as ex: BG=np.array(list(ex.map(bkg,range(NT),chunksize=8)))
    lev=np.median(BG,(1,2)); print('background',round(time.time()-t0),'range',lev.min(),lev.max(),flush=True)
    np.savetxt(DIR+'/bg.txt',np.c_[T,lev])
    RES=os.environ.get('RESUME')=='1'   # star subtraction already finished, only project
    for n in ('fw','ww') if not RES else ():
        with open(DIR+f'/{n}{TAG}.f2','wb') as f: f.truncate(NT*NY*NX*2)
    medblocks(np.zeros((9,2,2),'f4'),np.array([[0,9]]))
    os.environ['OPENBLAS_NUM_THREADS']='1'
    with ProcessPoolExecutor(int(os.environ.get('WORKERS','3'))) as ex:   # about 2.6 GB each
        for y in ex.map(block,[y for y in range(0,NY,128) if y<ROWS[1] and y+128>ROWS[0] and (TILES is None or any(t[0]==y for t in TILES))] if not RES else []): print('rows',y,round(time.time()-t0),flush=True)
    yy,xx=np.mgrid[0:NG,0:NG]; wd=g.wcs_pix2world(np.c_[xx.ravel(),yy.ravel()],0); xy=w.all_world2pix(wd,0,quiet=True); MAP=np.array([xy[:,1],xy[:,0]]); SEL=None
    if TILES is not None:   # project only grid points inside the cleaned tiles (and 4 px around)
        SEL=np.zeros(NG*NG,bool)
        for y,x in TILES: SEL|=(xy[:,0]>x-4)&(xy[:,0]<x+132)&(xy[:,1]>y-4)&(xy[:,1]<y+132)
        SEL=np.flatnonzero(SEL); MAP=MAP[:,SEL]
    B=np.memmap(DIR+f'/ww{TAG}.f2','f2','r',shape=(NT,NY,NX)); q=(B[::40,max(ROWS[0],0)//128*128:ROWS[1]] if TILES is None else np.stack([B[::40,y:y+128,x:x+128] for y,x in TILES])).astype('f4'); DREF=float(np.median(q[q>0]))*float(np.sum(psf1(np.arange(-3,4))**2)**2)
    print('project; one-bin noise of a point source (e-/s)',1/np.sqrt(DREF),flush=True)
    with open(DIR+f'/nd{TAG}.i2','wb') as f: f.truncate(2*2*NT*NG*NG)
    with ProcessPoolExecutor(min(4,2*int(os.environ.get('WORKERS','4')))) as ex: list(ex.map(project,range(NT),chunksize=8))
    json.dump(dict(NG=NG,SN=SN,SD=SD,DREF=DREF),open(DIR+f'/proj{TAG}.json','w'))
    for n in ('fw','ww'): os.remove(DIR+f'/{n}{TAG}.f2')
    print('done',round(time.time()-t0),flush=True)
