"""Check one track with separate code. The CCD-sector must have been loaded (load.py, ephem.py) and cleaned (clean.py).
usage: check.py DIR OUT --track COL ROW BTJD DCOL DROW [--box 6] [--drate .4] [--tag _inj]
COL,ROW: science pixels counted from 0 (calibrated frame column minus 44); DCOL,DROW: mean pixels per day over the sector.
Searches +-box pixels and +-drate px/day around the track, for prograde orbits and, as control, the reversed motion.
Reports S/N of the whole track, of four quarters of the time, and leaves a stamp OUT.png."""
import sys,argparse,json
import numpy as np
ap=argparse.ArgumentParser(); ap.add_argument('dir');ap.add_argument('out');ap.add_argument('--track',nargs=5,type=float);ap.add_argument('--box',type=int,default=6);ap.add_argument('--drate',type=float,default=.4);ap.add_argument('--tag',default='')
q=ap.parse_args(); sys.argv=['x',q.dir,'x','--tag',q.tag]
import search as S
from scipy.ndimage import map_coordinates
c,r,t,dc,dr=q.track
def plane(col,row): return S.g.all_world2pix(S.w.all_pix2world([[col,row]],0),0)[0]
half=(S.T[-1]-S.T[0])/2; p0=plane(c,r); p=plane(c+dc,r+dr); vel=p-p0; mid=p0+vel*(S.tm-t)
FLIP=1
for S.FAC,FLIP in ((1.,1),(1.25,1),(1.,-1),(1.25,-1)):   # circular speed first, then 1.25 times that (near-parabolic)
   #   a track that no prograde orbit fits is a reversed control track: use the shapes of the opposite motion
    U,dist,sh=S.trials(*mid,max(.3,np.hypot(*vel)-q.drate*1.5),np.hypot(*vel)+q.drate*1.5,.04)
    k=np.hypot(*(U-FLIP*vel).T)<=q.drate; U,dist,sh=U[k],dist[k],FLIP*sh[k]
    if len(U)>=20: break
assert len(U), 'no orbit in the model fits this track in either sense'
# the given point is at time t, so move each trial start by the difference between its shape and a straight line
n=q.box; yy,xx=np.mgrid[-n:n+1,-n:n+1]
ZN=np.sqrt(S.pj['SD'])/S.pj['SN']
def cube(center,sh1,h):
    y,x=np.mgrid[-h:h+1,-h:h+1]; N=np.zeros((S.NT,2*h+1,2*h+1));D=N.copy()
    for b in range(S.NT):
        X=center[0]+sh1[b,0];Y=center[1]+sh1[b,1]; x0=int(np.floor(X))-h;y0=int(np.floor(Y))-h
        if x0<0 or y0<0 or x0+2*h+2>=S.NG or y0+2*h+2>=S.NG: continue
        if x0<4 or y0<4 or x0+2*h+7>=S.NG or y0+2*h+7>=S.NG: continue
        yy_=y+Y-y0+4; xx_=x+X-x0+4   # cubic, on a patch with a 4 pixel rim
        for A,o in ((S.M[0],N),(S.M[1],D)): o[b]=map_coordinates(A[b,y0-4:y0+2*h+7,x0-4:x0+2*h+7].astype(float),[yy_,xx_],order=3)
        D[b]=np.maximum(D[b],0)
    return N,D
def snr(N,D): d=D.sum(0); return np.where(d>.02*D.shape[0]*S.pj['SD'],N.sum(0)*ZN/np.sqrt(np.maximum(d,1)),0)
def best(sign):
    b=(-99,)
    for i in range(len(U)):
        s=sign*sh[i]; at=np.array([np.interp(t,S.T,s[:,j]) for j in (0,1)]); cen=p0-at
        z=snr(*cube(cen,s,n)); m=z.max()
        if m>b[0]: j=np.unravel_index(z.argmax(),z.shape); b=(m,i,cen+[j[1]-n,j[0]-n])
    return b
def spread(sign,cen,m=600,seed=1):
    """robust width of S/N for random tracks: same rates, starts 15 to 120 px away. Should be 1 for ideal noise."""
    g=np.random.default_rng(seed); z=[]; kk=np.arange(S.NT)
    for _ in range(m):
        a=g.uniform(0,2*np.pi); w=np.rint(cen+g.uniform(15,120)*np.array([np.cos(a),np.sin(a)])+sign*sh[g.integers(len(U))]).astype(int)
        ok=(w>=0).all(1)&(w<S.NG).all(1)
        if ok.mean()<.6: continue
        v=S.M[:,kk[ok],w[ok,1],w[ok,0]].astype(float).sum(1)
        if v[1]>.15*S.NT*S.pj['SD']: z.append(v[0]*ZN/np.sqrt(v[1]))
    lo,hi=np.percentile(z,[15.87,84.13]); return (hi-lo)/2
out={'given_track_is_reversed':FLIP==-1}   # 'forward' below always means the track as given
for name,sg_ in (('forward',1),('reversed',-1)):
    m,i,cen=best(sg_); N,D=cube(cen,sg_*sh[i],12); z=snr(N,D); edges=np.linspace(S.T[0],S.T[-1]+1e-6,5)
    qs=[float(snr(N[a],D[a])[12,12]) for a in [(S.T>=edges[j])&(S.T<edges[j+1]) for j in range(4)]]
    ring=np.hypot(*np.mgrid[-12:13,-12:13])>4
    sky=S.g.all_pix2world([cen],0)[0]; e=S.w.all_world2pix([sky],0,quiet=True)[0]; ends=S.w.all_world2pix(S.g.all_pix2world(cen+sg_*sh[i][[0,-1]],0),0,quiet=True)
    N0=N.sum(0)[12,12];D0=D.sum(0)[12,12]
    sg=spread(sg_,cen); out[name]=dict(sn=round(float(m/sg),2),spread=round(float(sg),2),sn_raw=round(float(m),2),sn_local=round(float((z[12,12]-np.median(z[ring]))/np.std(z[ring])),2),quarters_raw=[round(v,2) for v in qs],rate=round(float(np.hypot(*U[i])),3),dist_circ=round(float(dist[i]),2),
      flux=round(float(N0*ZN*np.sqrt(S.pj['SD'])/max(D0,1)/np.sqrt(S.pj['DREF'])),3),btjd_mid=round(S.tm,4),ra=round(float(sky[0]),5),dec=round(float(sky[1]),5),col=round(float(e[0]),2),row=round(float(e[1]),2),start=ends[0].round(1).tolist(),end=ends[1].round(1).tolist()); out[name+'_z']=z
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f,ax=plt.subplots(1,2,figsize=(7,3.4))
for x,name in zip(ax,('forward','reversed')): im=x.imshow(out.pop(name+'_z'),origin='lower',cmap='gray',vmin=-4,vmax=8); x.set_title(f"{name} S/N {out[name]['sn']}"); plt.colorbar(im,ax=x)
plt.tight_layout(); plt.savefig(q.out+'.png',dpi=90); json.dump(out,open(q.out+'.json','w'),indent=1); print(json.dumps(out,indent=1))
