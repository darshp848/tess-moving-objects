import sys,json; from tap import tap
for t,c in (('ivoa_nsa.exposure','ra_j2000'),('ivoa_raw.raw_all','s_ra'),('ivoa_nsa.siav1','s_ra')):
    try:
        cols=[l['column_name'] for l in tap(f"SELECT column_name FROM tap_schema.columns WHERE table_name='{t}'")]; print(t,cols[:70])
    except Exception as e: print(t,e)
L=tap("SELECT fileref,ra_j2000,dec_j2000,mjd_obs,date_obs,expnum,exptime,filter,proctype,prodtype,obstype,telescope,instrument,propid,plver,fwhm,magzero FROM ivoa_nsa.exposure WHERE ra_j2000 BETWEEN 187 AND 212 AND dec_j2000 BETWEEN 14 AND 28 AND exptime>=25",t=250)
print(len(L)); json.dump(L,open('../dat/nsa.json','w')); print(L[:3])
from collections import Counter; print(Counter((l['telescope'],l['instrument'],l['date_obs'][:4]) for l in L))
