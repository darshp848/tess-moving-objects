import gzip,glob,sys,json
from astropy.io import fits
ids=['630796-N5','634867-N6','634868-N6','650116-N6','721226-S4','730194-S3','730195-S3','966793-N21','1003721-N18','1003722-S3','1285454-N21']
for i in ids:
    f='/home/user/review2/dl/decam-%s.fits'%i
    b=open(f,'rb').read(2); h=fits.open(gzip.open(f) if b==b'\x1f\x8b' else f)
    a,b=h[0].header,h[-1].header
    if i==ids[0]: print([x.name for x in h],h[-1].data.shape); print(repr(a)); print(repr(b))
    print(i,{k:a.get(k,b.get(k)) for k in ['EXPNUM','FILENAME','DTNSANAM','ARCFILE','DATE-OBS','MJD-OBS','MJD-END','EXPTIME','FILTER','AIRMASS','OBSERVER','PROPID','PLVER','DTACQNAM']},{k:b.get(k) for k in ['CCDNUM','DETPOS','EXTNAME','FWHM','CTYPE1','AVSKY','ARAWGAIN','GAINA','PHOTZP','MAGZERO','WCSCAL','RADESYS','EQUINOX']},h[-1].data.shape)
