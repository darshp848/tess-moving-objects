"""JPL small-body identification at the two unmatched peaks of S44 1-3 (box +-0.2 deg, Earth centre: TESS is under 25 arcsec away at these distances, mid-sector)."""
import json, time, numpy as np, requests
def f(v, neg): return ('M' if v < 0 and neg else '') + '%02d-%02d-%05.2f' % (abs(v)//1, abs(v)*60 % 60//1, abs(v)*3600 % 60)
out={}
for n,ra,dec in (('slow z14.7',43.3869,26.6162),('fast z11.0',40.0776,16.9072)):
    c=.2/np.cos(np.radians(dec))
    q={'mpc-code':'500','obs-time':'%.5f'%(2457000+2512.32),'fov-ra-lim':f((ra-c)/15,0)+','+f((ra+c)/15,0),'fov-dec-lim':f(dec-.2,1)+','+f(dec+.2,1),'two-pass':'true','suppress-first-pass':'true','sb-kind':'a'}
    for k in range(3):
        try:
            r=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params=q,timeout=170); j=r.json()
            if 'n_second_pass' in j:
                F=j.get('fields_second') or j.get('fields_first'); D=j.get('data_second_pass',[])
                out[n]=dict(n=j['n_second_pass'], fields=F, rows=D); break
            out[n]=dict(error=str(j)[:300])
        except Exception as e: out[n]=dict(error=type(e).__name__)
        time.sleep(3)
    q2=out[n]; print(n, q2.get('n'), q2.get('error'), q2.get('fields'))
    for row in q2.get('rows',[]):
        print('   ',row[0],row[3:])
json.dump(out,open('results/wider/sbident_s44.json','w'),indent=0)
