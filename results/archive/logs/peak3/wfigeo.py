import glob,numpy as np,json
from lcogeo import eph,f,Time,WCS,fits
for fn in sorted(glob.glob('wfi/*.fits')):
    H=fits.open(fn); h=H[0].header; ex=h['EXPTIME']; jm=h['MJD-OBS']+2400000.5+ex/172800; a,b=eph.sky(f,[jm],'809'); a,b=a[0,0],b[0,0]
    if fn.endswith('08:42.276.fits'):
        print(len(H),{k:h.get(k) for k in ('DATE-OBS','MJD-OBS','EXPTIME','RA','DEC','AIRMASS','HIERARCH ESO TEL AIRM START','HIERARCH ESO INS FILT1 NAME','HIERARCH ESO DET WIN1 DIT1','HIERARCH ESO TEL AMBI FWHM START','HIERARCH ESO OBS NAME')}); print({k:H[1].header.get(k) for k in ('NAXIS1','NAXIS2','CTYPE1','CRVAL1','CRVAL2','CRPIX1','CRPIX2','CD1_1','CD1_2','CD2_1','CD2_2','HIERARCH ESO DET OUT1 PRSCX','HIERARCH ESO DET OUT1 OVSCX','HIERARCH ESO DET OUT1 RON','HIERARCH ESO DET OUT1 GAIN','EXTNAME')})
    s=[]
    for k in range(1,len(H)):
        w=WCS(H[k].header); x,y=w.all_world2pix(a,b,0); nx,ny=H[k].header['NAXIS1'],H[k].header['NAXIS2']; 
        if -100<x<nx+100 and -100<y<ny+100: s.append((k,H[k].header.get('EXTNAME'),round(float(x)),round(float(y)),nx,ny))
    print(fn[4:],'pred %.5f %.5f'%(a,b),h['DATE-OBS'],ex,s)
