"""Chip of a DECam exposure that holds a place, from the pointing in the header and the layout of the camera (rows of chips, checked on the images at hand)."""
import json,glob,numpy as np,warnings,sys;warnings.filterwarnings('ignore')
from astropy.io import fits;from astropy.wcs import WCS;from astropy.coordinates import SkyCoord;import astropy.units as u
ROW=[range(29,32),range(25,29),range(20,25),range(14,20),range(8,14),range(1,8)];LAY={}
for i,r in enumerate(ROW):
    for j,n in enumerate(r):
        LAY[f'N{n}']=(-(5.5-i)*.1645,(j-(len(r)-1)/2)*.3106);LAY[f'S{n}']=((5.5-i)*.1645,(j-(len(r)-1)/2)*.3106)
P={}
for f in sorted(glob.glob('hdr/*decam*.fits')):
    h=fits.open(f);h0=h[0].header;x=[y for y in h if y.data is not None][0];ny,nx=x.data.shape;c=WCS(x.header).all_pix2world(nx/2,ny/2,0);g=lambda k:x.header.get(k,h0.get(k))
    P[f]=(g('CENTRA'),g('CENTDEC'),g('TELRA'),g('TELDEC'),float(c[0]),float(c[1]))
    n=f.split('-')[-1][:-5];e=f.split('-')[1]
    try:
        t=SkyCoord(str(g('TELRA')),str(g('TELDEC')),unit=('hourangle','deg'));s=SkyCoord(c[0],c[1],unit='deg');d=(s.ra-t.ra).wrap_at(180*u.deg).deg*np.cos(s.dec.rad),(s.dec-t.dec).deg
    except Exception as z: d=repr(z)[:60]
    print(e,n,'chip center minus pointing E,N',np.round(d,3),'layout dec, east',np.round(LAY[n],3))
W=json.load(open('wide.json')) if __import__('os').path.exists('wide.json') else {}
for k,B in W.items():
    f=f'hdr/{k}.fits'
    if f not in P: continue
    t=SkyCoord(str(P[f][2]),str(P[f][3]),unit=('hourangle','deg'))
    for b in B:
        s=SkyCoord(b[2],b[3],unit=('hourangle','deg'));e=(s.ra-t.ra).wrap_at(180*u.deg).deg*np.cos(s.dec.rad);n=(s.dec-t.dec).deg
        for c,(dn,de) in LAY.items():
            if abs(n-dn)<.066 and abs(e-de)<.142: print('ASTEROID',k,b[0],'V',b[5],c)
