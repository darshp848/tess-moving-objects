"""Measured anchor: known objects recovered and reversed peaks per survey field, by latitude, epoch, Galactic latitude."""
import sys,csv,json,collections as C
sys.path.insert(0,'/home/user/tess-moving-objects'); import search.collect as c
S=__file__.rsplit('/',1)[0]
F={(int(r['sector']),int(r['cam']),int(r['ccd'])):r for r in csv.DictReader(open('/home/user/tess-moving-objects/FIELDS.csv'))}
T=C.defaultdict(lambda:C.Counter()); seen=set(); secs=C.defaultdict(list); names=C.defaultdict(set)
for b,f,r in c.files():
    k=(r['sector'],r['cam'],r['ccd'],r['mode'])
    if 'epoch2' in f or 'gates' in f or k in seen: continue
    seen.add(k); q=F.get(k[:3])
    if not q: print('no field row',k); continue
    lat='12' if abs(float(q['ecl_lat']))<18 else '24'; ep='ep1' if k[0]<27 else 'ep2'; gal='gal<15' if abs(float(q['gal_lat']))<15 else 'gal>15'
    rec=[o for o in r['known_in_range'] if (o['z'] or 0)>=7.5 and o['r']>4.5]
    for g in ('all',lat,ep,gal,lat+ep):
        t=T[(r['mode'],g)]; t['fields']+=1; t['rev7.5']+=r['count']['rev']['7.5']; t['fwd7.5']+=r['count']['fwd']['7.5']; t['known']+=len(rec); names[(r['mode'],g)]|={o['name'] for o in rec}
    s=r.get('seconds'); 
    if isinstance(s,dict): secs[(r['mode'],ep)].append(sum(v for v in s.values() if isinstance(v,(int,float))))
import statistics as st
for k in sorted(T): t=T[k]; n=t['fields']; print(k,dict(t),'distinct',len(names[k]),'per field: known %.2f rev %.2f fwd %.2f'%(t['known']/n,t['rev7.5']/n,t['fwd7.5']/n))
for k,v in secs.items(): print(k,'median min per field',round(st.median(v)/60,1),'n',len(v), 'p90',round(sorted(v)[int(.9*len(v))]/60,1))
