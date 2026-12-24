from env import *
from astropy.io import fits
(SC/'sim').mkdir(exist_ok=True); rng=np.random.default_rng(0)
import glob
L=[('c4d_180523_045832',1),('c4d_180523_050003',2)]; names={'c4d_180523_045832':'decam-750148-N25','c4d_180523_050003':'decam-750149-N25'}
for r,k in L:
    h=fits.open(SC/'ccd'/f'{names[r]}.fits')[-1]; a=np.array(h.data,float); a=np.where(np.isfinite(a),a,0); H=h.header.copy(); o=np.full((4146,2160),1000.); o+=rng.normal(0,2,o.shape); ny,nx=a.shape; o[51:51+ny,57:57+nx]+=a+800; o[50:,1080:2104]*=1.; o[50:,1080:2104]=(o[50:,1080:2104]-1000)*1.04+1000; H['CRPIX1']+=57+20; H['CRPIX2']+=51-12
    fits.PrimaryHDU(o.astype('f4'),header=H).writeto(SC/'sim'/f'sim{k}.fits',overwrite=True); print(a.shape)
