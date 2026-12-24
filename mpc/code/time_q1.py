import glob,os,json,requests,time,sys
from astropy.io import fits
from astropy.time import Time
from astropy.coordinates import SkyCoord
from concurrent.futures import ThreadPoolExecutor
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E={}
for f in sorted(glob.glob(S+'/img/*.image.fits')):
  h=fits.open(f); p=h[0].header; b=os.path.basename(f).split('.')[0]; n=b.split('-')[1]
  if n in E: continue
  t0=Time(p['DATE-OBS']); to=Time(p['OPENSHUT']); ex=p['EXPTIME']
  c=SkyCoord(p['TELRA'],p['TELDEC'],unit=('hourangle','deg'))
  mid=t0+ex/86400; mid=t0+ (ex/2)/86400
  mm=(p['MJD-OBS']+p['MJD-END'])/2 if 'MJD-END' in p else None
  E[n]=dict(chip=b,mid=mid.isot,mjd=mid.utc.mjd,ex=ex,open=(to-t0).sec,mjdmid=(mm-mid.mjd)*86400 if mm else None,mjdobs=(p['MJD-OBS']-t0.mjd)*86400,ra=c.ra.deg,dec=c.dec.deg,filt=p['FILTER'][:1],dark=p.get('DARKTIME'),wcscal=p.get('WCSCAL'))
json.dump(E,open('exp.json','w'),indent=1,default=float)
for n,e in E.items(): print(n,e)
