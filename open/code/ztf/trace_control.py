import zsum,controls,sys,numpy as np
no=sys.argv[1];s=zsum.Run(no,32,lambda seed,n:controls.make(no,n=n,**({} if not seed else dict(cseed=seed))))
s.nsh=7000;s.prep();s.Gf=s.G.astype('f4');print('linerr',s.linerr,'sd',s.sd.round(1),'cells',s.cells)
T=np.array([r['t'] for r in s.L]);R,D=controls.truth(no,T);ex=((R-s.mid[:,0]+180)%360-180)*np.cos(np.radians(s.mid[:,1]))*3600;ey=(D-s.mid[:,1])*3600
def fit(ex,ey):
    W=np.sqrt(np.tile(s.W/s.W.sum(),2));y=np.r_[ex,ey]-s.shm;th=np.linalg.lstsq((s.G*W).T,y*W,rcond=None)[0];return th,np.sqrt((((th@s.G-y)*W)**2).sum())
th,e=fit(ex,ey);A,off=zsum.lay(s.A);B,_=zsum.lay(s.B);s.AB=np.stack([A,B],-1)
print('theta',th.round(1),'resid rms',e.round(2),'dist to pool',s.tree.query(th[2:])[0],'R',s.R0)
for w in s.win: print(int(w.sum()),'S/N truth',s.ev(A,B,off,w,th[None]).round(2),'share of weight',(s.W[w].sum()/s.W.sum()).round(2))
d=[s.tree.query(fit(s.Xo[o,0],s.Xo[o,1])[0][2:])[0] for o in range(200)];print('other orbits to pool',np.percentile(d,[50,90,99]).round(2))

import time
for K,M in ((300,40),(1000,40),(1000,100),(3000,40)):
    t0=time.time();F=s.search(K=K,M=M,only=[(0,0)],trace=th,inner=60);print(K,M,F[0,0][0],'%.0fs'%(time.time()-t0),flush=True)
