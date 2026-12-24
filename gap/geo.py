"""Boundaries of one camera: which pixel edges meet, gap width, direction of ecliptic motion.  python -m gap.geo SECTOR CAM"""
import numpy as np, sys
from astropy.io import fits
from astropy.wcs import WCS
from astropy.wcs import Sip
from astropy.coordinates import SkyCoord
import astropy.units as u
from search import known
def wcs(s,c,k):
    h=fits.Header()
    for a,b in known.field(s,c,k)['header'].items(): h[a]=b
    w=WCS(h).celestial
    if w.sip is not None: w.sip=Sip(w.sip.a,w.sip.b,w.sip.ap,w.sip.bp,w.sip.crpix-np.array([44.,0]))
    w.wcs.crpix[0]-=44; return w
if __name__=='__main__':
    s,c=map(int,sys.argv[1:3]); W={k:wcs(s,c,k) for k in (1,2,3,4)}
    for a in (1,2,3,4):
        ra,dec=W[a].all_pix2world([[1024,1024]],0)[0]; e=SkyCoord(ra*u.deg,dec*u.deg).barycentrictrueecliptic
        p=SkyCoord(e.lon-1*u.deg,e.lat,frame='barycentrictrueecliptic').icrs; q=W[a].all_world2pix([[p.ra.deg,p.dec.deg]],0)[0]-1024
        print(s,c,a,'ecl %.2f %.2f'%(e.lon.deg,e.lat.deg),'westward unit',(q/np.hypot(*q)).round(3))
        for nm,pt in dict(left=(0,1024),right=(2047,1024),bottom=(1024,0),top=(1024,2047)).items():
            sk=W[a].all_pix2world([pt],0)
            for b in (1,2,3,4):
                if b==a: continue
                try: r=W[b].all_world2pix(sk,0,quiet=True)[0]
                except Exception as x: continue
                d=np.maximum(np.maximum(-r,r-2047),0); 
                if np.hypot(*d)<400: print('   ',nm,'edge of',a,'-> chip',b,'at',r.round(1),'gap %.0f px'%np.hypot(*d))
