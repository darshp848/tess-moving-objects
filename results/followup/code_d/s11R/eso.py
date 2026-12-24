"""ESO archive: list of OmegaCAM, VIRCAM and other images near the predicted path. Header facts only."""
from joint import *; import requests,csv,io
P=np.load(D+'post.npy')[:300]; lo,hi=float(sys.argv[1]),float(sys.argv[2]); O,_=orbits(P,[m0+lo,m0+hi])
def tap(q):
    r=requests.get('https://archive.eso.org/tap_obs/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q,MAXREC=20000),timeout=(10,100)); print(r.status_code,r.text[:200] if r.status_code!=200 else ''); return list(csv.DictReader(io.StringIO(r.text)))
for a in np.arange(lo,hi,20.):
    b=min(a+20,hi); U=O.seen(*observer(m0+(a+b)/2,'309'))[0]; m=np.median(U,1); ra,de=[float(v) for v in known.unit2sky(m/np.linalg.norm(m))]
    for q in tap(f"SELECT dp_id,instrument,filter_path,ra,dec,exposure,mjd_obs,prog_id,dp_cat,release_date,object FROM dbo.raw WHERE instrument IN ('OMEGACAM','VIRCAM') AND dp_cat='SCIENCE' AND mjd_obs BETWEEN {m0+a:.2f} AND {m0+b:.2f} AND ra BETWEEN {ra-5:.2f} AND {ra+5:.2f} AND dec BETWEEN {de-4:.2f} AND {de+4:.2f}"):
        t=float(q['mjd_obs']); U=O.seen(*observer(t,'309'))[0]; m=np.median(U,1); r1,d1=[float(v) for v in known.unit2sky(m/np.linalg.norm(m))]; e,n=f.offsets(U,r1,d1); dx,dy=(float(q['ra'])-r1)*np.cos(np.radians(d1)),float(q['dec'])-d1
        if max(abs(dx),abs(dy))<(.75 if q['instrument']=='OMEGACAM' else .9): print(round(t-m0,3),q['dp_id'],q['filter_path'],q['exposure'],'offset of the pointing deg',round(dx,2),round(dy,2),'half"',round(float(np.percentile(np.hypot(e,n),95))),q['prog_id'],q['release_date'],q['object'],flush=True)
