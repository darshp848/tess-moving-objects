"""Pan-STARRS1 stacks: S/N within 0.6 arcsec of places. ps1.py name ra dec ..."""
import sys,io,os,requests,numpy as np,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter
sys.path[:0]=['/home/user/fu','/home/user/fu/tools/b']; import archives as A
O='/home/user/data/fu/s0007_1_3_slow_1666_1976/dec/'; a=sys.argv[1:]
for n,ra,de in zip(a[::3],map(float,a[1::3]),map(float,a[2::3])):
    t=requests.get('https://ps1images.stsci.edu/cgi-bin/ps1filenames.py',params=dict(ra=ra,dec=de,filters='griz',type='stack'),timeout=(10,60)).text.splitlines(); h=t[0].split()
    for l in t[1:]:
        r=dict(zip(h,l.split())); fn=O+f"ps1_{n}_{r['filter']}.fits"
        if not os.path.exists(fn):
            u='https://stpubdata.s3.amazonaws.com/panstarrs/ps1/public'+r['filename']
            with fits.open(io.BufferedReader(A.RangeFile(u),1<<18),lazy_load_hdus=True) as f:
                h_=f[1]; hd=h_.header; w=WCS(hd); x,y=[int(round(float(v))) for v in w.all_world2pix(ra,de,0)]; y0,x0=max(0,y-250),max(0,x-250); d=np.asarray(h_.section[y0:y+251,x0:x+251],float)
                if 'BSOFTEN' in hd: d=hd['BOFFSET']+2*hd['BSOFTEN']*np.sinh(d/1.0857362)
                w=w.deepcopy(); w.wcs.crpix-=[x0,y0]; fits.PrimaryHDU(d.astype('f4'),w.to_header()).writeto(fn,overwrite=True)
        f=fits.open(fn)[0]; d=f.data.astype(float); hd=f.header; bad=~np.isfinite(d); d=np.where(bad,0,d-np.nanmedian(d)); G=gaussian_filter(d,2.0); s=1.48*np.median(abs(G[~bad]-np.median(G[~bad]))); yy,xx=np.indices(d.shape)
        w=WCS(hd); R,D=w.all_pix2world(xx,yy,0); q=np.hypot((R-ra)*np.cos(np.radians(de)),D-de)*3600; m=(G/s); 0
        print(n,r['filter'],'max S/N within 0.6" %.1f, at the place %.1f, max within 2" %.1f'%(m[q<.6].max(),m.flat[q.argmin()],m[q<2].max()),'bad pixels',int(bad[q<1.5].sum()),'share of the field above 3.5: %.3f'%(m>3.5).mean())
