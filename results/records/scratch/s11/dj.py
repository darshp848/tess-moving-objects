# noise diagnosis on the whole chip, away from the place
import sys; from astropy.io import fits; import numpy as np; from pathlib import Path
D=Path('arch')
mad=lambda z:1.48*np.nanmedian(np.abs(z-np.nanmedian(z)))
for f in sorted(D.glob('*.fz')):
    for x in fits.open(f):
        if x.header.get('NAXIS',0)==2:
            a=np.array(x.data,float); h=x.header; print(f.name[4:40],a.shape,{k:h.get(k) for k in ('CCDNUM','DATASECA','BIASSECA','DATASECB','BIASSECB','TRIMSEC','CCDSEC','DETSEC','GAINA','GAINB','RDNOISEA','LTV1','LTV2','CRPIX1','CRPIX2','EXPTIME','FILTER') if h.get(k) is not None}); s=a[1000:1400,300:700]; t=a[1000:1400,1400:1800]; print('   median A,B',np.nanmedian(s).round(3),np.nanmedian(t).round(3),'pixel noise (neighbour difference)',(mad(s[:,1:]-s[:,:-1])/1.414).round(3),(mad(t[:,1:]-t[:,:-1])/1.414).round(3),'overscan' if a.shape[1]==2160 else '',np.median(a[1000:1400,10:50]).round(1) if a.shape[1]==2160 else '',mad(a[1000:1400,10:50]).round(2) if a.shape[1]==2160 else '')
p=fits.open(D/'c4d_180713_004947_ori_hdu35.fits.fz')[0].header; print({k:p.get(k) for k in ('OBJECT','PROPID','EXPTIME','EXPREQ','DATE-OBS','ZD','AIRMASS','MOONANGL','SKYSTAT','DIMMSEE','PROGRAM','OBSTYPE','FILTER')})
