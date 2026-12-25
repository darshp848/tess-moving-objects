"""Is P4 in the NOIRLab Source Catalog DR2 (the detections that OrbitSift and Giorgi linked)?  Exposure in the table, detections within 3 arcsec of our place, and how many in the area as a control."""
import requests,json,os,time
S=os.environ['S']; P=json.load(open(S+'/known/pos.json'))['A36']['positions']; out={}
def q(s,t=150):
    for k in range(4):
        try:
            r=requests.get('https://datalab.noirlab.edu/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=s),headers={'User-Agent':'research-client'},timeout=t).text
            if 'ERROR' not in r[:900]: return r.strip()
            e=r[r.find('ERROR'):][:200]
        except Exception as x: e=repr(x)[:150]
        time.sleep(10*(k+1))
    return 'NO ANSWER '+e
out['exposures']=q("select exposure,expnum,mjd,filter,exptime,nmeas,depth95 from nsc_dr2.exposure where expnum in (488158,660462,660463,661964,661967,669945,670328,1321786)"); print(out['exposures'],flush=True)
for p in P:
    import ours; m=ours.iso(p['utc_mid'])-2400000.5
    for r,n in ((3/3600,'3 arcsec'),(60/3600,'60 arcsec')):
        x=q(f"select measid,objectid,exposure,mjd,filter,ra,dec,mag_auto,magerr_auto,fwhm,flags from nsc_dr2.meas where 't'=q3c_radial_query(ra,dec,{p['ra_deg']:.6f},{p['dec_deg']:.6f},{r:.6f}) and mjd between {m-.02} and {m+.02}"); out[f"{p['exp']} {n}"]=x; L=x.split('\n'); print(p['exp'],n,len(L)-1,L[1:4] if n[0]=='3' or 'NO' in x else '',flush=True)
    json.dump(out,open(S+'/known/work/nsc.json','w'),indent=1)
