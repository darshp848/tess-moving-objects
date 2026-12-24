import sys, json, time, numpy as np
sys.path.insert(0,'/home/user/tess-moving-objects'); sys.path.insert(0,sys.argv[1])
import strip
from search import clean, known, load
from search.clib import direct
from pathlib import Path
clean.asteroids = lambda meta: []      # no asteroid mask here: only V<19 movers over 20 px/day, not needed for this test
if __name__=='__main__':
    d=Path('/home/user/tess-moving-objects/data/ix'); mode=sys.argv[2]; t0=time.time()
    if not (d/f't_{mode}.json').exists(): strip.clean_strip(d, mode)
    print('cleaned', time.time()-t0, flush=True)
    meta=json.load(open(d/'meta.json')); w=load.get_wcs(meta); t=np.array(json.load(open(d/f't_{mode}.json')))
    H=known.horizons('28978', False, t[0]-1, t[-1]+1, step='6h')
    bt,ra,dec,V=H[0],H[1],H[2],H[3]
    xx,yy=known.sky2pix(w, np.interp(t,bt,ra), np.interp(t,bt,dec))
    N=np.load(d/f'N_{mode}.npy',mmap_mode='r'); D=np.load(d/f'D_{mode}.npy',mmap_mode='r')
    T=len(t); g=np.minimum((np.arange(T)*8)//T,7).astype('i4')
    def z_of(dx,dy):
        a,b=direct(N,D,xx[None]+dx[:,None],yy[None]+dy[:,None],g,8,clean.UN,clean.UD); return a,b,a.sum(1)/np.sqrt(np.maximum(b.sum(1),1e-3))
    print('track x',xx[[0,T//2,-1]].round(1),'y',yy[[0,T//2,-1]].round(1),'V',np.median(V))
    a,b,z=z_of(np.zeros(1),np.zeros(1))
    r=np.random.default_rng(1); n=4000; dx=r.uniform(-80,400,n); dy=r.uniform(-np.min(yy)+4, 250-np.max(yy), n); k=np.hypot(dx,dy)>15
    a0,b0,z0=z_of(dx[k],dy[k]); ok=b0.sum(1)>.25*np.median(b0.sum(1)); sd=1.4826*np.median(abs(z0[ok]-np.median(z0[ok])))
    print('on track: z', float(z[0]), 'noise unit', float(sd), 'z/unit', float(z[0]/sd))
    print('weight on track / median of shifted', float(b.sum()/np.median(b0.sum(1))))
    print('segments S/N', (a[0]/np.sqrt(np.maximum(b[0],1e-3))/sd).round(1).tolist()); print('segment weights/median', (b[0]/np.median(b0,0)).round(2).tolist())
    # map of offsets near the place
    g2=np.arange(-100,101,1.0); DX,DY=[q.ravel() for q in np.meshgrid(g2,np.arange(-60,61,1.0))]
    m=(yy.min()+DY>2)&(yy.max()+DY<286)&(xx.min()+DX>0); a1,b1,z1=z_of(DX[m],DY[m]); z1=np.where(b1.sum(1)>.25*np.median(b0.sum(1)),z1/sd,-9)
    i=np.argsort(-z1)[:5]; print('best offsets (dx,dy,z):', [(float(DX[m][j]),float(DY[m][j]),round(float(z1[j]),1)) for j in i])
