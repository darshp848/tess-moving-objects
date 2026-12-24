"""Drop clumps of one-date detections (bright-star halos, spikes, planets) and places static within a visit.
usage: clean.py prep.npz out.npz [radius=15] [maxnb=4]"""
import sys,numpy as np,time
from scipy.spatial import cKDTree
def run(d,rad=15.,mx=4):
    cd=np.cos(np.radians(d['dec'].mean())); y=d['dec']*3600; ra=d['ra']
    P=np.c_[ra*3600*np.cos(np.radians(d['dec'])),y] if np.ptp(d['ra'])<40 else None
    T=cKDTree(P,balanced_tree=False,compact_nodes=False); k=max(mx+2,3)
    dd,_=T.query(P,k=k,workers=4,distance_upper_bound=rad); crowded=np.isfinite(dd[:,mx+1])
    dd,ii=T.query(P,k=4,workers=4,distance_upper_bound=0.5); jd=np.r_[d['jd'],1e9]
    static=((abs(jd[ii]-d['jd'][:,None])>0.04)&np.isfinite(dd)).any(1)
    # sky lost: random points
    rng=np.random.default_rng(1); q=rng.uniform(P.min(0),P.max(0),(300000,2)); near=T.query(q,k=1,workers=4)[0]<120
    lost=np.isfinite(T.query(q[near],k=mx+1,workers=4,distance_upper_bound=rad)[0][:,mx]).mean()
    return crowded,static,lost,near.sum()/300000*np.prod(np.ptp(P,axis=0))/3600**2
if __name__=='__main__':
    t=time.time(); d=dict(np.load(sys.argv[1])); rad=float(sys.argv[3]) if len(sys.argv)>3 else 15.; mx=int(sys.argv[4]) if len(sys.argv)>4 else 4
    c,s,lost,area=run(d,rad,mx); k=~c&~s
    print(f"in {len(c)} crowded {c.mean():.3f} static {s.mean():.3f} left {k.sum()} sky lost {lost:.4f} of {area:.0f} sq deg, {time.time()-t:.0f} s")
    np.savez(sys.argv[2],**{q:v[k] for q,v in d.items()})
