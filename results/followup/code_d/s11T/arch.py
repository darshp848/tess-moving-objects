import requests,json
u='https://astroarchive.noirlab.edu/api/adv_search/find/?limit=5000'
q={"outfields":["archive_filename","instrument","telescope","proc_type","prod_type","obs_type","ifilter","exposure","dateobs_center","ra_center","dec_center","proposal","release_date","md5sum"],"search":[["ra_center",225.5,232.5],["dec_center",-43.0,-38.5],["dateobs_center","2018-10-01","2019-12-15"],["obs_type","object"],["proc_type","instcal"]]}
r=requests.post(u,json=q,timeout=(10,120));print(r.status_code,r.text[:300]);
if r.ok:
    J=r.json();json.dump(J,open('/home/user/data/fu/s0011_1_2_slow_1848_1333/arch.json','w'));print(len(J))
