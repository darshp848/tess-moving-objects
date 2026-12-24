import numpy as np,requests,json,time
from astropy.time import Time; from astropy.coordinates import Angle; import astropy.units as u
E=np.load('/home/user/data/fu/review_s7/eph_geo.npy'); UA={'User-Agent':'python-requests'}
for date in ('2015-01-10T07:27:00','2017-11-13T05:58:00','2019-01-20T00:00:00','2019-01-28T05:03:00','2021-01-25T03:02:00','2024-01-30T02:45:00','2026-12-24T00:00:00'):
    m=Time(date).mjd; ra=np.interp(m,E[:,0],E[:,1]); de=np.interp(m,E[:,0],E[:,2])
    rs=Angle(ra,u.deg).to_string(unit=u.hour,sep='-',precision=2,pad=True); ds=Angle(abs(de),u.deg).to_string(unit=u.deg,sep='-',precision=1,pad=True); ds=('M'+ds) if de<0 else ds
    for k in range(2):
        try:
            r=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params={'sb-kind':'a','mpc-code':'500','obs-time':date.replace('T','_'),'fov-ra-center':rs,'fov-dec-center':ds,'fov-ra-hwidth':'0.1','fov-dec-hwidth':'0.1','two-pass':'true','suppress-first-pass':'true','req-elem':'false','mag-required':'false'},headers=UA,timeout=(10,150)); j=r.json()
            rows=j.get('data_second_pass') or []; f=j.get('fields_second_pass') or []
            print(date,'place',rs,ds,'HTTP',r.status_code,'objects within 0.1 deg half-width (geocentre):',len(rows),'| n_first_pass',j.get('n_first_pass'),j.get('message',''),flush=True)
            for x in rows: print('     ',x,flush=True)
            if not rows and 'n_second_pass' not in j: print('     keys',list(j.keys()),str(j)[:300])
            break
        except Exception as e: print(date,'ERR',type(e).__name__,str(e)[:80],flush=True)
    time.sleep(1)
for box in (["a|RG|39.5|44","i|RG|16.5|20.5","om|RG|230|245"],["i|RG|17.9|19.0","om|RG|235|240","a|RG|30|200"]):
    r=requests.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api',params={'fields':'full_name,a,e,i,om,w,ma,epoch,first_obs,last_obs','sb-cdata':json.dumps({"AND":box})},headers=UA,timeout=(10,150)); j=r.json(); print('SBDB',box,'count',j.get('count'),flush=True)
    for x in j.get('data',[]): print('    ',x,flush=True)
