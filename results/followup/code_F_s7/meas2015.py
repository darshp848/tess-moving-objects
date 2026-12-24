"""Session F: the single-exposure NSC DR2 measurements of the 2015-03-08 source of p1 (object 84893_7211)."""
import json
from tap import q
m = q("SELECT measid,objectid,exposure,ccdnum,filter,mjd,x,y,ra,raerr,dec,decerr,mag_auto,magerr_auto,fwhm,class_star,flags FROM nsc_dr2.meas WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,110.816164,7.642028,0.0006)", tries=4)
for r in m: print(r)
json.dump(m, open('/home/user/w7/nsc_p1_2015_meas.json', 'w'))
