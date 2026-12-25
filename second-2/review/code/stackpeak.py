"""Peaks in the DR10 stack near a measured place. usage: stackpeak.py stack.fits ra dec"""
import sys,numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy import ndimage as ndi
h=fits.open(sys.argv[1])[0]; w=WCS(h.header).celestial; X,Y=map(float,w.all_world2pix(float(sys.argv[2]),float(sys.argv[3]),0)); print('place px',X,Y)
for b,im in zip('griz',h.data):
    s=ndi.gaussian_filter(im.astype(float),1.8); sg=1.4826*np.median(abs(s-np.median(s))); mx=(s==ndi.maximum_filter(s,5))
    print(b,[(round((i-X)*-.262,2),round((j-Y)*.262,2),round(s[j,i]/sg,1)) for j,i in zip(*np.where(mx)) if np.hypot(i-X,j-Y)<14 and s[j,i]>2.5*sg],'(dRA*cos, dDec arcsec, S/N)')
