import sys, json, shutil, subprocess, numpy as np
sys.path.insert(0,'/home/user/tess-moving-objects'); sys.path.insert(0,sys.argv[1])
import strip
from search import clean, known, load, prf
from search.clib import direct
from pathlib import Path
clean.asteroids = lambda meta: []
if __name__=='__main__':
    d=Path('/home/user/tess-moving-objects/data/ix'); e=Path('/home/user/tess-moving-objects/data/ix_inj'); e.mkdir(exist_ok=True)
    meta=json.load(open(d/'meta.json')); w=load.get_wcs(meta); tb=np.array([b['btjd'] for b in meta['bins']]); ib=[b['bin'] for b in meta['bins']]
    H=known.horizons('28978', False, tb[0]-1, tb[-1]+1, step='6h')
    pos=lambda t: np.c_[known.sky2pix(w, np.interp(t,H[0],H[1]), np.interp(t,H[0],H[2]))]
    print('RA Dec', np.median(H[1]).round(3), np.median(H[2]).round(3))
    subprocess.run(['cp','--sparse=always',d/'cube.npy',e/'cube.npy']); shutil.copy(d/'meta.json',e); shutil.copy(d/'ref.npy',e)
    C=np.lib.format.open_memmap(e/'cube.npy',mode='r+')
    off=[(dx,dy) for dx in (60,130,200,270) for dy in (-115,-75,45,85)]
    sub=(np.arange(3)-1)/3*meta['hours']/24; P=pos((tb[:,None]+sub).ravel()).reshape(len(tb),3,2)
    fl=10**(-.4*(19.373-.65-20.44))
    for dx,dy in off:
        Q=P+[dx,dy]; A=prf.model(39,1,3,float(Q[:,1,0].mean()),float(Q[:,1,1].mean())); c=np.rint(Q[:,1]).astype(int)
        K=sum(prf.stamp(A,Q[:,k,0]-c[:,0],Q[:,k,1]-c[:,1]) for k in range(3))/3
        for i in range(len(tb)):
            cx,cy=c[i]
            if 5<=cx<2043 and 5<=cy<2043:
                z=np.array(C[ib[i],cy-5:cy+6,cx-5:cx+6],'f4'); C[ib[i],cy-5:cy+6,cx-5:cx+6]=z+(fl*K[i]).astype('f4')
    C.flush(); strip.clean_strip(e,'slow')
    t=np.array(json.load(open(e/'t_slow.json'))); P=pos(t); g=np.minimum((np.arange(len(t))*8)//len(t),7).astype('i4')
    def zz(f,off):
        N=np.load(f/'N_slow.npy',mmap_mode='r'); D=np.load(f/'D_slow.npy',mmap_mode='r'); o=np.array(off,float)
        a,b=direct(N,D,P[None,:,0]+o[:,0:1],P[None,:,1]+o[:,1:2],g,8,clean.UN,clean.UD); return a.sum(1)/np.sqrt(np.maximum(b.sum(1),1e-3))
    z1=zz(e,off); z0=zz(d,off); u=1.43
    print('planted z/unit', (z1/u).round(1).tolist()); print('median planted', float(np.median(z1/u)), 'same places without', float(np.median(z0/u)), 'Ixion itself', float(zz(e,[(0,0)])[0]/u))
    Q=P; print('track', Q[0].round(1), Q[-1].round(1), 'bins with position', int(np.isfinite(P[:,0]).sum()), len(P))
