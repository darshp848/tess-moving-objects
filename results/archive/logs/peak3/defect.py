import glob,sys,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/peak3'); import fringe
from astropy.io import fits; from scipy.ndimage import gaussian_filter
P='/tmp/claude-0/s/710951617327/scratchpad/p3/'; T=np.load(P+'fringe.npy').astype(float); x0,y0,y1=2700,1000,2800; X,Y=4049-x0,1865-y0; R=[]; W=[]
for fn in sorted(glob.glob(P+'fr/*.fz')):
    H=fits.open(fn); a=H['SCI'].data[y0:y1,x0:].astype(float); b=H['BPM'].data[y0:y1,x0:]>0; H.close(); d,src,sd=fringe.flat(a,b|~np.isfinite(a)); k=(d*T)[~src].sum()/(T*T)[~src].sum(); e=np.where(src,0,d-k*T); f=gaussian_filter(e,2.1); sf=1.4826*np.median(abs(f[~src])); sk=np.median(a); print(fn[-28:-8],'sky %.0f'%sk,'filtered value at chip place %.2f sigma'%(f[Y,X]/sf),'source there' if src[Y,X] else ''); 
    if not src[Y,X]: R.append(f[Y,X]/sk); W.append((sf/sk)**-2)
R,W=np.array(R),np.array(W); print('mean relative residual %.5f +- %.5f'%((R*W).sum()/W.sum(),W.sum()**-.5),len(R)); print('in the LCO night: 650 e- sky -> filtered counts',(R*W).sum()/W.sum()*650,'; object peak expected (filtered)',229/(4*np.pi*2.1**2))
