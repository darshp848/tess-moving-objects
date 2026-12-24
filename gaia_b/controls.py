"""Control skies for the independent linker.
rev : Gaia's position mirrored through the barycentre. shift : every 2-day block moved on the sky by its own random 0.15-0.5 deg offset.
usage: controls.py clean.npz planets.npz out.json mode seed0 nseeds   (mode real, rev, shift, shiftrev)"""
import sys,json,time,numpy as np
import tracklets
from both import both,ok,weak
def shifted(d,seed):
    rng=np.random.default_rng(seed); u,_=tracklets.frame(d); l=np.degrees(np.arctan2(u[:,1],u[:,0]));b=np.degrees(np.arcsin(u[:,2]))
    k=np.floor(d['jd']/2).astype(int); k-=k.min(); n=k.max()+1; r=rng.uniform(.15,.5,n);f=rng.uniform(0,2*np.pi,n)
    l=np.radians(l+(r*np.cos(f))[k]);b=np.radians(b+(r*np.sin(f))[k]); e=tracklets.EPS
    x,y,z=np.cos(b)*np.cos(l),np.cos(b)*np.sin(l),np.sin(b); Y,Z=y*np.cos(e)-z*np.sin(e),y*np.sin(e)+z*np.cos(e)
    o=dict(d); ra=np.degrees(np.arctan2(Y,x)); o['ra']=ra if np.ptp(ra)<300 else ra%360; o['dec']=np.degrees(np.arcsin(Z)); return o
def one(d,pl,mode,seed):
    rev='rev' in mode; q=shifted(d,seed) if 'shift' in mode else d
    i,j=tracklets.build(q,rev); F,_,_=both(q,i,j,pl,rev)
    return dict(mode=mode,seed=seed,tracklets=len(i),accepted=sum(map(ok,F)),weak=sum(map(weak,F)),links=[dict(n=f[0],vis=f[1],chi=round(float(f[2]),2),r=round(float(f[3]),2),a=round(float(f[4]),1),arc=round(float(f[6]))) for f in F])
if __name__=='__main__':
    d=dict(np.load(sys.argv[1]));pl=np.load(sys.argv[2]); out=[]
    for s in range(int(sys.argv[5]),int(sys.argv[5])+int(sys.argv[6])):
        t=time.time(); o=one(d,pl,sys.argv[4],s); out.append(o); json.dump(out,open(sys.argv[3],'w'),default=float)
        print(o['mode'],s,'tracklets',o['tracklets'],'links by visits',np.bincount([f['vis'] for f in o['links']],minlength=6).tolist(),'accepted',o['accepted'],'weak',o['weak'],[f for f in o['links'] if f['vis']>=4],round(time.time()-t),'s',flush=True)
