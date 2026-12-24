"""NSC DR2 single measurements in a small box: nscq.py RA DEC HALF_ARCSEC"""
import sys,requests,numpy as np
ra,de,R=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3])/3600; c=np.cos(np.radians(de))
q=f"SELECT exposure,filter,mjd,ra,dec,mag_auto,magerr_auto,fwhm,class_star FROM nsc_dr2.meas WHERE ra BETWEEN {ra-R/c:.6f} AND {ra+R/c:.6f} AND dec BETWEEN {de-R:.6f} AND {de+R:.6f}"
t=requests.get('https://datalab.noirlab.edu/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=(10,90)).text; print(t[:3000])
