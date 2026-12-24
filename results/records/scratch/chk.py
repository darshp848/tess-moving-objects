import sys,json,gzip,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search.known import *
for o in json.loads(gzip.open(CACHE/'distant.json.gz').read()):
    d=o.get('Principal_desig')
    if d in('2010 WD81','2026 XZ5'): print({k:o.get(k) for k in ('Principal_desig','Other_desigs','H','a','e','i','Epoch','Arc_years','Num_opps','Num_obs','Ref','Last_obs')})
    for n,a,e,i in (('TNO-1',58.619,.36451,21.93),('TNO-2',62.645,.451,16.40),('TNO-3',53.993,.31112,27.135),('TNO-4',41.474,.0184,22.711),('TNO-5',46.109,.3168,24.299),('TNO-6',46.401,.165,26.313),('TNO-7',43.695,.114,22.742),('TNO-8',43.94,.0994,25.90),('TNO-9',39.22,.2394,16.70),('TNO-10',55.25,.3034,27.23),('TNO-11',39.01,.364,21.64)):
        if abs(o['i']-i)<.06 and abs(o['a']-a)<1.2 and abs(o['e']-e)<.03: print(n,'~',d,o['H'],o['a'],o['e'],o['i'],o.get('Arc_years'),o.get('Ref'))
for f,s,c in (('54598',19,2),('136472',23,2)):
    J=json.loads((OUT.parent/f'prior/full/known/{f}.json').read_text())['ephemeris']; A=np.array([[float(v) for v in r[:3]] for r in J])
    w=wcs_of(field(s,1,c)); x,y=sky2pix(w,A[:,1],A[:,2]); xx,yy=w.all_world2pix(A[:,1:3],0,quiet=True).T
    z=[z for z in load_known(s,1,c) if z['desig']==f][0]; T=np.array(z['track'])
    n=sky2unit(A[:,1],A[:,2]); tb=A[:,0]-2457000+69.184/86400+(tess(s)(A[:,0]-2457000).T*n).sum(0)/CLIGHT
    r=np.hypot(CubicSpline(tb,x)(T[:,0])-T[:,1],CubicSpline(tb,y)(T[:,0])-T[:,2])
    q=(T[:,0]>tb[0])&(T[:,0]<tb[-1])
    print(f,'mine vs prior JSON px max',r[q].max(),'sip inverse vs astropy',np.nanmax(np.hypot(x-xx,y-yy)))
    m=match(s,1,c,z['btjd_mid'],z['x']+1,z['y'],z['vx'],z['vy']); print([(a['desig'],a['sep_px'],a['dv']) for a in m])
