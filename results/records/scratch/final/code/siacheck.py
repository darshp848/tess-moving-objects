import sys,json,numpy as np; sys.path.insert(0,'/home/user/review2'); import eph; from sia import sia
from astropy.time import Time
x=np.load('/home/user/review2/state_b.npy'); C=np.load('/home/user/review2/cov_b.npy')
T=[('2015-04-10T04:27:01',.1),('2015-04-11T04:00:32',.1),('2016-02-29T07:03:31',.1),('2017-03-16T07:00:53',.1),('2017-03-28T05:12:33',.1),('2017-03-29T05:06:26',.1),('2017-05-22T01:31:06',.1),('2018-02-13T07:54:06',.1),('2018-02-14T08:04:36',.1),('2018-02-25T07:33:24',.2),('2018-03-14T06:26:55',.1),('2021-02-20T09:02:53',.1),('2021-03-25T06:19:47',.1),('2021-06-01T01:03:52',.1),('2023-05-09T01:58:50',.1),('2024-04-01T04:17:06',.1),('2025-06-01T03:22:38',.1),('2025-06-01T03:28:43',.1),('2025-07-16T00:24:11',.1)]
m=Time([t[0] for t in T]).mjd; p,c=eph.eph(m,x=x,cov=C)
for (t,w),q,cc in zip(T,p,c):
    print('==',t,'%.6f %.6f'%tuple(q),'sig %.2f %.2f'%tuple(np.sqrt(np.diag(cc))),flush=True)
    for coll in ('nsa','raw_all'):
        try: tb=sia(coll,*q,size=.002)
        except Exception as e: print(coll,repr(e)[:100]); continue
        for r in tb:
            try: d=abs(Time(str(r['date_obs'])[:26]).mjd-Time(t).mjd)
            except Exception: continue
            if d<w: print('  ',coll,str(r['date_obs']),r['exptime'],r['prodtype'],r['proctype'],str(r['access_url'])[:200])
