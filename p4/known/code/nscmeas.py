"""Detections of the catalogue within 3 arcsec of P4 in every exposure of nscexp.json; and within 6 arcmin of the place, to show that the catalogue holds the area (control)."""
import os,json
S=os.environ['S']; src=open(S+'/known/code/nsc.py').read(); i=src.index('def q('); exec("import requests,time\n"+src[i:src.index("out['exposures']")])
out={}
for e in json.load(open(S+'/known/work/nscexp.json')):
    x=q(f"select measid,objectid,mjd,filter,ra,dec,mag_auto,magerr_auto,fwhm,flags,class_star from nsc_dr2.meas where exposure='{e['exposure']}' and 't'=q3c_radial_query(ra,dec,{e['p4_ra']:.6f},{e['p4_dec']:.6f},{90/3600:.6f})",280); L=[l.split(',') for l in x.split('\n')[1:]] if 'NO ANSWER' not in x else None
    import numpy as np,core
    if L is None: out[e['exposure']]=dict(answer=x[:200]); print(e['exposure'],x[:120],flush=True); continue
    s=[float(np.linalg.norm(core.unit(float(l[4]),float(l[5]))-core.unit(e['p4_ra'],e['p4_dec']))*core.AS) for l in L]; n=[dict(sep_arcsec=round(a,2),ra=float(l[4]),dec=float(l[5]),mag=float(l[6]),err=float(l[7]),fwhm=float(l[8]),flags=l[9],objectid=l[1],measid=l[0]) for a,l in sorted(zip(s,L),key=lambda z:z[0]) if a<3]; out[e['exposure']]=dict(filter=e['filter'],within_90arcsec=len(L),within_3arcsec=n); print(e['exposure'],e['filter'],'in 90 arcsec',len(L),'P4',[(z['sep_arcsec'],z['mag'],z['err']) for z in n],flush=True)
    json.dump(out,open(S+'/known/work/nscmeas.json','w'),indent=1)
print('DONE')
