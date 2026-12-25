"""OpenRSI list (Hugging Face, huangzs/decam-tno-candidates): place of each body on the first night of its ephemeris, and measured places of the bodies with the nearest planes. Control: one row put on our path."""
import csv,json,os,glob,numpy as np,core,ours
S=os.environ['S']; W=S+'/known/web/hf/'; o=json.load(open(S+'/known/o.json'))['A36']; X=np.array(o['state']); out={}
def pl(jd,c=None): jd=np.atleast_1d(jd); ob=core.earth(core.utc2tdb(jd)); d=core.look(X,o['epoch'],core.utc2tdb(jd),ob,core.P,core.MASS); return d/np.linalg.norm(d,axis=1)[:,None]
def col(r,*n): return next(r[k] for k in r for m in n if k.lower()==m)
for f in ('ephemerides.csv','rubin_ephemerides.csv'):
    R=list(csv.DictReader(open(W+f))); L={}
    for r in R: L.setdefault(next(iter(r.values())),r)
    t=lambda r: (lambda x: float(x)+2400000.5 if x.replace('.','').isdigit() else ours.iso(x if 'T' in x or ' ' in x else x+'T00:00:00'))(col(r,'mjd_utc','mjd','utc','time_utc','date_utc','date','night'))
    j=np.array([t(r) for r in L.values()]); u=core.unit(np.array([float(col(r,'ra_deg','ra')) for r in L.values()]),np.array([float(col(r,'dec_deg','dec')) for r in L.values()])); s=np.degrees(np.linalg.norm(pl(j)-u,axis=1)); k=np.argsort(s)[:4]; n=list(L); out[f]=dict(rows=len(R),bodies=len(L),nearest=[(n[i],round(float(s[i]),2)) for i in k]); print(f,out[f],'date',j.min(),j.max())
for g in sorted(glob.glob(W+'b/*.csv')):
    R=[r for r in csv.DictReader(open(g))]; j=np.array([ours.iso(col(r,'utc','time_utc','obstime','utc_mid').replace(' ','T')) if any(k.lower() in('utc','time_utc','obstime','utc_mid') for k in r) else float(col(r,'mjd_utc','mjd'))+2400000.5 for r in R]); u=core.unit(np.array([float(col(r,'ra_deg','ra')) for r in R]),np.array([float(col(r,'dec_deg','dec')) for r in R])); s=np.degrees(np.linalg.norm(pl(j)-u,axis=1)); out[g[-8:-4]]=dict(positions=len(R),nearest_deg=round(float(s.min()),2)); print(g[-8:-4],out[g[-8:-4]])
json.dump(out,open(S+'/known/work/openrsi.json','w'),indent=1)
