import requests,sys,json
H={'User-Agent':'astro-research-client/1.0'}
P=json.load(open('w/pred.json')); pts={'sdss2000':(328.685862,-8.543133),'cfht2001':(329.366396,-7.578175),'sdss2001':(329.227612,-7.619787)}
out={}
for n,(r,d) in pts.items():
    for lay in ('ls-dr10','ls-dr9'):
        try:
            q=requests.get('https://www.legacysurvey.org/viewer/%s/cat.fits'%lay,params=dict(ralo=r-.005,rahi=r+.005,declo=d-.005,dechi=d+.005),headers=H,timeout=60); open('dl/cat_%s_%s.fits'%(n,lay),'wb').write(q.content); print(n,lay,q.status_code,len(q.content))
        except Exception as e: print(n,lay,repr(e)[:100])
    for k in ('mean','stack','detection'):
        try: q=requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/%s.csv'%k,params=dict(ra=r,dec=d,radius=8/3600.,pagesize=500),headers=H,timeout=90); open('dl/ps_%s_%s.csv'%(n,k),'w').write(q.text); print(n,k,q.status_code,q.text.count('\n'))
        except Exception as e: print(n,k,repr(e)[:100])
    for lay in ('ls-dr10','ls-dr9'):
      for t in ('jpg','fits'):
        try: q=requests.get('https://www.legacysurvey.org/viewer/cutout.'+t,params=dict(ra=r,dec=d,layer=lay,pixscale=.262,size=120,bands='grz'),headers=H,timeout=90); open('dl/cut_%s_%s.%s'%(n,lay,t),'wb').write(q.content); print(n,lay,t,q.status_code,len(q.content))
        except Exception as e: print(n,lay,t,repr(e)[:100])
    s="SELECT id,ra,dec,gmag,rmag,imag,zmag,ndet,class_star,mjd,deltamjd FROM nsc_dr2.object WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,%f,%f,0.0015)"%(r,d)
    try: q=requests.get('https://datalab.noirlab.edu/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=s),headers=H,timeout=90); open('dl/nsc_%s.csv'%n,'w').write(q.text); print(n,'nsc',q.text[:600])
    except Exception as e: print(n,'nsc',repr(e)[:100])
