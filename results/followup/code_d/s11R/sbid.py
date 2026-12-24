"""JPL sb_ident around a place and time."""
import sys,requests
ra,de,t=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]; w=sys.argv[4] if len(sys.argv)>4 else '0.1'
h=int(ra/15); m=(ra/15-h)*60; s=(m-int(m))*60; d=abs(de); dm=(d-int(d))*60; ds=(dm-int(dm))*60
p={'two-pass':'true','suppress-first-pass':'true','req-elem':'false','mpc-code':'W84','obs-time':t,'fov-ra-center':f'{h:02d}-{int(m):02d}-{s:05.2f}','fov-dec-center':f"{'M' if de<0 else ''}{int(d):02d}-{int(dm):02d}-{ds:04.1f}",'fov-ra-hwidth':w,'fov-dec-hwidth':w}
for k in range(3):
    try: r=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params=p,timeout=(10,100)); break
    except Exception as e: print(type(e).__name__)
print(r.url); print(r.text[:900]); j=r.json(); print(r.status_code,{k:v for k,v in j.items() if k in('n_first_pass','n_second_pass','message','error')}); print(j.get('fields_second')); [print(x) for x in (j.get('data_second_pass') or [])[:20]]
