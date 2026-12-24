"""Worker E direct shift-and-stack.
usage: search.py DIR OUT.json [--tiles j,i;j,i|all] [--rate 6 18] [--reverse] [--tag _inj] [--dv .08]
Motion: prograde orbit seen from TESS. For each trial sky rate the distance is the one at which a circular orbit gives that rate."""
import sys,json,time,ctypes,argparse,os
import numpy as np
from numpy.ctypeslib import ndpointer as P
from concurrent.futures import ThreadPoolExecutor
ap=argparse.ArgumentParser(); ap.add_argument('dir');ap.add_argument('out');ap.add_argument('--tiles',default='all');ap.add_argument('--rate',nargs=2,type=float,default=[6,18])
ap.add_argument('--reverse',action='store_true');ap.add_argument('--tag',default='');ap.add_argument('--dv',type=float,default=.08);ap.add_argument('--thr',type=float,default=6);ap.add_argument('--rebin',type=int,default=1,help='coadd this many bins (faster, more smear)');ap.add_argument('--threads',type=int,default=4)
a=ap.parse_args(); sys.argv=['x',a.dir]
import clean as C
K=0.01720209895
T=C.T;NT=C.NT;NG=C.NG
if os.path.exists(f'{a.dir}/proj{a.tag}.json'):   # absent when only the geometry is needed (inject.py)
    pj=json.load(open(f'{a.dir}/proj{a.tag}.json')); M=np.memmap(f'{a.dir}/nd{a.tag}.i2','i2','r',shape=(2,NT,NG,NG))
if a.rebin>1:
    grp=np.floor(T*24/a.rebin).astype(int); ids=np.unique(grp); R_=np.zeros((2,len(ids),NG,NG),'i2')
    def coadd(k):
        for c in (0,1): R_[c,k]=np.clip(M[c][np.where(grp==ids[k])[0]].sum(0,dtype='i4'),-32000,32000)
    with ThreadPoolExecutor(4) as ex: list(ex.map(coadd,range(len(ids))))
    T=np.array([T[grp==q].mean() for q in ids]); M=R_; NT=len(T); print('coadded to',NT,flush=True)
eph=np.loadtxt(a.dir+'/tess.txt'); tm=(T[0]+T[-1])/2; E=np.array([np.interp(np.r_[T,tm],eph[:,0],eph[:,i]) for i in (1,2,3)]).T; E0=E[-1];E=E[:-1]
w,g=C.grid(); r,d=np.radians(g.wcs.crval); cv=np.array([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]); ev=np.array([-np.sin(r),np.cos(r),0]); nv=np.cross(cv,ev)
inv=np.linalg.inv(g.pixel_scale_matrix)
eps=np.radians(23.4392911); pole=np.array([0,-np.sin(eps),np.cos(eps)])
def pix(p):
    q=p@cv; xi=np.degrees(np.stack([(p@ev)/q,(p@nv)/q])); return (inv@xi).T+1123.5
def unit(x,y):
    s=np.radians(g.pixel_scale_matrix@np.array([x-1123.5,y-1123.5])); v=cv+s[0]*ev+s[1]*nv; return v/np.linalg.norm(v)
tt=T-tm
def rate(z): return np.polyfit(tt,z,1)[0]
FAC=1.   # own speed / circular speed that fixes the distance of each trial
def trials(x,y,rmin,rmax,dv):
    """shift tables [nv,nt] for a tile centred at plane pixel x,y"""
    n=unit(x,y); l=np.cross(pole,n); l/=np.linalg.norm(l); b=np.cross(n,l)
    ds=np.geomspace(2.5,80,400); tab=[]
    for dist in ds:
        R=E0+n*dist; rr=np.linalg.norm(R)
        z=pix(n*dist-(E-E0)); base=rate(z)
        J=np.stack([rate(pix(n*dist+np.outer(tt,q)*1e-3))/1e-3 for q in (l,b)],1); tab.append((dist,K/np.sqrt(rr),base,J))
    h=np.arange(-rmax-dv,rmax+2*dv,dv); u,v=np.meshgrid(h,h); s=np.hypot(u,v); q=(s>=rmin)&(s<=rmax); U=np.c_[u[q],v[q]]
    own=np.array([(np.linalg.inv(J)@(U-base).T).T/vc for _,vc,base,J in tab])   # [nd,nU,2] own transverse speed / circular
    f=np.hypot(own[...,0],own[...,1])-FAC; keep=[]
    for i in range(len(U)):
        c=np.where((f[:-1,i]*f[1:,i]<0)&(own[:-1,i,0]>.3))[0]   # prograde, inclination below about 72 deg
        for j in c[:2]: keep.append((i,ds[j]+(ds[j+1]-ds[j])*f[j,i]/(f[j,i]-f[j+1,i]),*own[j,i],tab[j][1]))
    sh=np.empty((len(keep),NT,2))
    for k,(i,dist,ol,ob,vc) in enumerate(keep):
        V=(l*ol+b*ob)*vc; z=pix(n*dist+np.outer(tt,V)-(E-E0)); sh[k]=z-[x,y]
    return U[[k[0] for k in keep]],np.array([k[1] for k in keep]),sh
lib=ctypes.CDLL('/root/work/stack.so'); f=lib.stack; f.restype=None
I2=P('i2',flags='C');f.argtypes=[ctypes.c_void_p,ctypes.c_void_p]+[ctypes.c_int]*6+[I2,I2,ctypes.c_float,ctypes.c_float,P('f4'),P('i4'),P('f8')]
S=256
def tile(ji):
    j,i=ji; y0=100+j*S;x0=100+i*S; t0=time.time(); U,dist,sh=trials(x0+S/2-.5,y0+S/2-.5,*a.rate,a.dv)
    if a.reverse: sh=-sh
    q=np.rint(sh).astype('i2'); sx=np.ascontiguousarray(q[...,0]);sy=np.ascontiguousarray(q[...,1])
    best=np.full(S*S,-99,'f4');arg=np.zeros(S*S,'i4');hist=np.zeros(403)
    f(M[0].ctypes.data,M[1].ctypes.data,NT,NG,y0,x0,S,len(U),sx,sy,np.sqrt(pj['SD'])/pj['SN'],.15*C.NT*pj['SD'],best,arg,hist)
    mean=hist[1]/max(hist[0],1); h=np.cumsum(hist[3:])/max(hist[0],1); lo,hi=np.interp([.1587,.8413],h,np.arange(400)/10-20+.1); sg=max((hi-lo)/2,.1); med=(hi+lo)/2
    B=((best-med)/sg).reshape(S,S); A=arg.reshape(S,S); pk=[]; W=B.copy()
    for _ in range(40):
        k=np.unravel_index(np.argmax(W),W.shape); z=W[k]
        if z<a.thr: break
        v=A[k]; pk.append(dict(sn=round(float(z),2),raw=round(float(best[k[0]*S+k[1]]),2),x=int(x0+k[1]),y=int(y0+k[0]),u=round(float(U[v,0]),3),v=round(float(U[v,1]),3),rate=round(float(np.hypot(*U[v])),3),dist=round(float(dist[v]),2)))
        W[max(0,k[0]-12):k[0]+13,max(0,k[1]-12):k[1]+13]=-99
    print(f'tile {j},{i} trials {len(U)} sigma {sg:.2f} max {B.max():.2f} n {len(pk)} {time.time()-t0:.0f}s',flush=True)
    return dict(tile=[j,i],trials=len(U),sigma=float(sg),peaks=pk)
def native(p):
    s=g.all_pix2world([[p['x'],p['y']]],0); c=w.all_world2pix(s,0,quiet=True)[0]; p.update(ra=round(float(s[0,0]),5),dec=round(float(s[0,1]),5),col=round(float(c[0]),1),row=round(float(c[1]),1),btjd=round(tm,4))
if __name__=='__main__':
    L=[(j,i) for j in range(8) for i in range(8)] if a.tiles=='all' else [tuple(map(int,q.split(','))) for q in a.tiles.split(';')]
    with ThreadPoolExecutor(a.threads) as ex: R=list(ex.map(tile,L))
    for r_ in R:
        for p in r_['peaks']: native(p)
    json.dump(dict(dir=a.dir,rate=a.rate,reverse=a.reverse,dv=a.dv,tiles=R),open(a.out,'w'))
    for p in sorted([p for r_ in R for p in r_['peaks']],key=lambda p:-p['sn'])[:15]: print(p)
