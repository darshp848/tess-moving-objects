"""Part 4, step 1: does the published orbit of A1 come back? Input: lead results/followup/peak3_final.json"""
import json,sys,numpy as np,time,orbit as O
d=json.load(open(sys.argv[1])); V=d['observations']; g=lambda k:np.array([o[k] for o in V],float)
mj,ra,de,sE,sN=(g(k) for k in('mjd_mid_utc','ra_deg','dec_deg','sigma_ra_cosdec_arcsec','sigma_dec_arcsec'))
t=time.time(); x,C,r,c=O.fit(np.array(d['orbit']['barycentric_icrf_state_au_auday']),mj,ra,de,sE,sN); e,s=O.el(x),O.elerr(x,C)
print('chi2',round(c,2),'published',d['orbit']['chi2'],time.time()-t,'s')
for k in ('a','e','i','q','node','peri','r'): print(k,e[k],s[k],'published',d['orbit']['elements_heliocentric'][k],d['orbit']['formal_sigma'][k])
