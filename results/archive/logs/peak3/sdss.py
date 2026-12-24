import sys,json,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects/tools/archive'); import eph,q
from astropy.table import Table
o=json.load(open(eph.ROOT+'/results/archive/peak3_orbit.json')); f=eph.integrate([o['state']],o['epoch'],2451000,2461500)
rows=[]
for y in range(1999,2010):
    j=np.arange(2451179.5+365.25*(y-1999),2451179.5+365.25*(y-1998)+1,5); eph.SITES.setdefault('645',None); ra,de=eph.sky(f,j,'645'); ra,de=ra[0],de[0]
    r=q.sql(f"select run,rerun,camcol,field,ra,dec,raMin,raMax,decMin,decMax,mjd_u,mjd_g,mjd_r,mjd_i,mjd_z,quality,score,psfWidth_g,psfWidth_r,psfWidth_i,airmass_r from Field where mjd_r between {j[0]-2400000.5} and {j[-1]-2400000.5} and raMax>{ra.min()-.05} and raMin<{ra.max()+.05} and decMax>{de.min()-.05} and decMin<{de.max()+.05}",'dr17')
    n=0
    for c in r or []:
        m=c['mjd_r']; m=m/86400 if m>1e6 else m
        a,b=eph.sky(f,[m+2400000.5],'645'); c['pra'],c['pde']=float(a[0,0]),float(b[0,0]); 
        if c['raMin']-.02<c['pra']<c['raMax']+.02 and c['decMin']-.02<c['pde']<c['decMax']+.02: rows.append(c); n+=1
    print(y,len(r or []),n)
for c in rows: print(c)
json.dump(rows,open('sdss_fields.json','w'))
