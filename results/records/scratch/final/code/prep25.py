import numpy as np,sep; from astropy.io import fits
D='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/final/'; t='1392531-S19'
h=fits.open('/home/user/tess-moving-objects/results/followup/peak3_2025/c4d_250601_032153_ooi_r_v1_ext18.fits.fz'); a=np.array(h[1].data,float); hd=h[1].header
bad=~np.isfinite(a)|(a>=.9*hd['SATURATE']); from scipy.ndimage import binary_dilation; bad=binary_dilation(bad,iterations=2)
a=np.where(np.isfinite(a),a,0); b=sep.Background(np.ascontiguousarray(a),mask=bad,bw=64,bh=64); g=(hd['GAINA']+hd['GAINB'])/2
rms=np.clip(b.rms(),1e-3,None); print('nonfinite+sat',bad.mean(),'sky rms',b.globalrms,'back',b.globalback,'expected from sky photons',np.sqrt(hd['AVSKY']/g+(hd['RDNOISEA']/g)**2))
iv=np.where(bad,0,1/rms**2); 
fits.HDUList([fits.PrimaryHDU(header=h[0].header),fits.ImageHDU(a.astype('f4'),header=hd)]).writeto(D+f'img/im_{t}.fits',overwrite=True,output_verify='silentfix')
fits.HDUList([fits.PrimaryHDU(),fits.ImageHDU(bad.astype('i2'))]).writeto(D+f'img/dq_{t}.fits',overwrite=True); fits.HDUList([fits.PrimaryHDU(),fits.ImageHDU(iv.astype('f4'))]).writeto(D+f'img/iv_{t}.fits',overwrite=True)
