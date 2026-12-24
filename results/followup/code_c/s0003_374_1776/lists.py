"""Exposure lists near the predicted path, 2018-07-15 to 2019-02-10. Lists only, no pixels."""
import orb,sys,json,re,csv,io,numpy as np,archives as A
from concurrent.futures import ThreadPoolExecutor
C=np.load(orb.W+'cloud.npy')[:600]; T=np.arange(58314,58526,2.); S=orb.sky(C,[orb.obs(t,'decam') for t in T])
med=lambda t:(np.interp(t,T,np.median(S[:,0],1)),np.interp(t,T,np.median(S[:,1],1)))
out=[]
# 1 SSOIS for a few cloud orbits
def ss(k):
    p=C[k]; e=orb.link.elements(orb.D,p); rho=1/p[4]; u=p[0]*orb.D.F[0]+p[1]*orb.D.F[1]+orb.D.F[2]; x=orb.D.o0+rho*u; v=rho*(p[2]*orb.D.F[0]+p[3]*orb.D.F[1])+rho*p[5]*u
    i=int(round(orb.T0-orb.TG[0])); el=A.state_to_elements(x-orb.PG[i,0],v-(orb.PG[i+1,0]-orb.PG[i-1,0])/2,orb.T0-2400000.5-rho/A.C)
    return A.exposures(el,58314,58524)
e=orb.els(C); r=e['r']; ks=[int(np.argmin(abs(r-x)+5*np.maximum(e['e']-.6,0)*3)) for x in np.percentile(r,[5,30,55,80,95])]
rows={}
with ThreadPoolExecutor(3) as ex:
    for f in [ex.submit(ss,k) for k in ks]:
        try: q=f.result(); print('ssois',len(q),flush=True)
        except Exception as x: print('ssois fail',repr(x)[:200]); continue
        for y in q: rows.setdefault((y['archive'],y['image']),y)
for y in rows.values(): out.append(dict(src='ssois',**y))
# 2 CADC TAP circles along the path
def tap(a):
    ra,de=med(a+3); Q=f"SELECT o.collection,o.instrument_name,o.observationID,p.productID,p.energy_bandpassName,p.time_bounds_lower,p.time_exposure,p.calibrationLevel,p.dataRelease FROM caom2.Observation AS o JOIN caom2.Plane AS p ON o.obsID=p.obsID WHERE INTERSECTS(CIRCLE('ICRS',{ra:.4f},{de:.4f},0.3),p.position_bounds)=1 AND p.time_bounds_lower BETWEEN {a} AND {a+6} AND o.collection NOT IN ('TESS','MAST','HST','JCMT','NEOSSAT','FUSE','BLAST','IRIS','WISE')"
    try: return a,list(csv.DictReader(io.StringIO(A.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync',dict(LANG='ADQL',FORMAT='csv',QUERY=Q),timeout=90).text)))
    except Exception as x: return a,repr(x)[:200]
with ThreadPoolExecutor(3) as ex:
    for a,q in ex.map(tap,np.arange(58314,58524,6.)):
        if isinstance(q,str): print('tap fail',a,q); continue
        for x in q: out.append(dict(src='cadc',**x))
# 3 Legacy viewer lists
for a in np.arange(58350,58490,4.):
    ra,de=med(a)
    try: t=A.get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer='ls-dr10')).text
    except Exception as x: print('leg fail',repr(x)[:100]); continue
    for c,k in set(re.findall(r'/viewer/ccd/ls-dr10/(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6})',t)): out.append(dict(src='legacy',at=a,ccd=c,image=k))
json.dump(out,open(orb.W+'lists.json','w'),default=float)
import collections
print(collections.Counter((x['src'],x.get('archive') or x.get('collection') or 'l') for x in out))
for x in sorted([x for x in out if x['src']=='ssois' and x['archive'] not in('ztf',)],key=lambda x:x['mjd']): print(x['archive'],x['image'][:40],round(x['mjd'],3),x['filt'],x['exptime'],round(x['ra'],3),round(x['dec'],3))
for x in out:
    if x['src']=='cadc': print(*list(x.values())[1:])
print(sorted({x['image'] for x in out if x['src']=='legacy' and '1807'<x['image'][4:8]<'1903'}), len({x['image'] for x in out if x['src']=='legacy'}))
