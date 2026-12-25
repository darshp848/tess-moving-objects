import sys; from astropy.io import fits; from astropy.wcs import WCS
S=sys.argv[1]
for n in ('602494','602495'):
    h=fits.open(f'{S}/dl/{n}p.fits.fz')
    for k,x in enumerate(h):
        if x.data is None and k==0: p=x.header; continue
        w=WCS(x.header); q=w.all_world2pix(329.3664,-7.57817,0); 
        if 0<q[0]<2080 and 0<q[1]<4128: print(n,k,x.header.get('EXTNAME'),q,x.data.dtype,x.data.shape,[x.header.get(z,p.get(z)) for z in('DATASEC','UTC-OBS','DATE-OBS','MJD-OBS','EXPTIME','FILTER','GAIN','CCDSUM','AIRMASS')]); hd=p.copy(); hd.extend(x.header.copy(strip=True),unique=False,update=True); fits.PrimaryHDU(x.data,hd).writeto(f'{S}/old/cfht-{n}.fits',overwrite=True,output_verify='silentfix')
