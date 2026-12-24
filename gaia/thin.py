"""Thin the couples of the deep run: drop those with a pair in a dense cell (pair limit reached) or without a row fainter than G 20.7.
usage: thin.py FIRSTREV LASTREV   (run inside the work folder; reads ph0/pairs, dp0/pairs, dp0/seeds; writes dp0/thin)"""
import numpy as np,glob,healpy as hp,os,sys
from concurrent.futures import ProcessPoolExecutor
def flags(f):
    z=np.load(f);b=os.path.basename(f);c=set(z['capcell'].tolist())
    g='ph0/pairs/'+b
    if os.path.exists(g):c|=set(np.load(g)['capcell'].tolist())
    px=hp.ang2pix(64,z['ra'][:,0].astype(float),z['dec'][:,0].astype(float),nest=True,lonlat=True);return z['a'],z['b'],np.isin(px,list(c)),z['g'].min(1)
if __name__=='__main__':
    F=[f for f in sorted(glob.glob('dp0/pairs/rev*.npz')) if int(sys.argv[1])<=int(f[-9:-4])<int(sys.argv[2])]
    with ProcessPoolExecutor(2) as e:R=list(e.map(flags,F,chunksize=20))
    a=np.concatenate([r[0] for r in R]);b=np.concatenate([r[1] for r in R]);k=np.concatenate([r[2] for r in R]);g=np.concatenate([r[3] for r in R]);print('pairs',len(a),'in dense cells',k.mean())
    o=np.lexsort((b,a));a,b,k,g=a[o],b[o],k[o],g[o];key=a*1.0
    os.makedirs('dp0/thin',exist_ok=True)
    def look(x,y):
        i=np.searchsorted(a,x)
        while True:
            m=(i<len(a)-1)&(a[np.minimum(i,len(a)-1)]==x)&(b[np.minimum(i,len(a)-1)]!=y)&(a[np.minimum(i+1,len(a)-1)]==x)
            if not m.any():break
            i=i+m
        i=np.minimum(i,len(a)-1);return k[i],g[i]
    for f in sorted(glob.glob('dp0/seeds/seeds_*.npz')):
        z=np.load(f);d1,g1=look(z['a1'],z['b1']);d2,g2=look(z['a2'],z['b2']);faint=(np.minimum(g1,g2)<19.2);q=~d1&~d2&faint
        print(f[-9:-4],len(d1),'outside dense',(~d1&~d2).sum(),'and with a row fainter than 20.7',q.sum(),flush=True);np.savez('dp0/thin/'+os.path.basename(f),**{c:z[c][q] for c in z.files})
