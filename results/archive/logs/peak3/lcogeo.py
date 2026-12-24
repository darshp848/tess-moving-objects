import json,sys,glob,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects/tools/archive'); import eph
from astropy.io import fits; from astropy.time import Time; from astropy.wcs import WCS
for l in open('ObsCodes.html'):
    if l[:3] in ('Q63','809','645','F51','T09'): eph.SITES[l[:3]]=(float(l[4:13]),float(l[13:21]),float(l[21:30]))
o=json.load(open(eph.ROOT+'/results/archive/peak3_orbit.json')); f=eph.integrate([o['state']],o['epoch'],2451000,2461500)
if __name__=='__main__':
    for fn in sorted(glob.glob('lco/*.fz')):
        h=fits.getheader(fn,1); jm=Time(h['DATE-OBS']).jd+h['EXPTIME']/172800; a,b=eph.sky(f,[jm],'Q63'); w=WCS(h); x,y=w.all_world2pix(a[0,0],b[0,0],0); print(fn[17:42],h['DATE-OBS'],h['EXPTIME'],'%.5f %.5f'%(a[0,0],b[0,0]),'x %.0f y %.0f'%(x,y),'fwhm %.2f sky %.0f air %.2f'%(h['L1FWHM'],h['L1MEAN'],h['AIRMASS']))
