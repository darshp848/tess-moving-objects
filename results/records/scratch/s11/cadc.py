from env import *
from search import followup as f
from matplotlib.path import Path as Poly
import csv,io,re
h,S=pickle.load(open(SC/'orbit.pkl','rb')); C=f.Cloud(S,300,-130,130); mj0=C.T0-2400000.5
for d in np.arange(-115,120,10.):
    U=C.at(mj0+d); ra,de,L,W=C.middle(mj0+d); r=L/60+1.6
    Q=f"SELECT o.collection,o.instrument_name,o.observationID,p.energy_bandpassName,p.time_bounds_lower,p.time_exposure,p.dataRelease,p.position_bounds FROM caom2.Observation AS o JOIN caom2.Plane AS p ON o.obsID=p.obsID WHERE INTERSECTS(CIRCLE('ICRS',{ra:.4f},{de:.4f},{r:.3f}),p.position_bounds)=1 AND p.time_bounds_lower BETWEEN {mj0+d-5} AND {mj0+d+5} AND o.collection NOT IN ('TESS','NEOSSAT') AND p.time_exposure>=20"
    try: R=list(csv.DictReader(io.StringIO(known.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync',dict(LANG='ADQL',FORMAT='csv',QUERY=Q),tries=3,timeout=90).text)))
    except Exception as e: print('no answer',d,str(e)[:80]); continue
    print(d,len(R),flush=True)
    for x in R: print('   ',x['collection'],x['instrument_name'],x['observationID'],x['energy_bandpassName'],x['time_bounds_lower'],x['time_exposure'],x['dataRelease'][:10],(x['position_bounds'] or '')[:90])
