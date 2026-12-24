"""Random prograde orbits seen from TESS, written as CCD pixel positions per bin. usage: inject.py DIR OUT.json N SEED"""
import sys,json,numpy as np
D,OUT,N,seed=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); sys.argv=['x',D,'x','--rate','6','18']
import search as S
rng=np.random.default_rng(seed); src=[]; ZP=20.44
while len(src)<N:
    x,y=rng.uniform(150,2100,2); want=rng.uniform(6,18); inc=np.radians(rng.uniform(-40,40)); fac=rng.uniform(.75,1.2) # own speed / circular speed
    n=S.unit(x,y); l=np.cross(S.pole,n); l/=np.linalg.norm(l); b=np.cross(n,l)
    def track(d):
        V=(l*np.cos(inc)+b*np.sin(inc))*fac*S.K/np.sqrt(np.linalg.norm(S.E0+n*d)); return S.pix(n*d+np.outer(S.tt,V)-(S.E-S.E0))
    ds=np.geomspace(4,40,300); r=np.array([np.hypot(*S.rate(track(d))) for d in ds]); i=np.argmin(abs(r-want)); z=track(ds[i])
    if abs(r[i]-want)>.3 or z.min()<20 or z.max()>2220: continue
    xy=S.w.all_world2pix(S.g.all_pix2world(z,0),0,quiet=True)
    if xy.min()<10 or xy.max()>2038: continue
    m=rng.uniform(19.5,22.5); src.append(dict(x=xy[:,0].round(3).tolist(),y=xy[:,1].round(3).tolist(),flux=float(10**(-.4*(m-ZP))),mag=float(m),rate=float(r[i]),dist=float(ds[i]),inc=float(np.degrees(inc)),fac=float(fac),px=float(np.interp(S.tm,S.T,z[:,0])),py=float(np.interp(S.tm,S.T,z[:,1]))))
json.dump(dict(src=src),open(OUT,'w')); print(len(src))
