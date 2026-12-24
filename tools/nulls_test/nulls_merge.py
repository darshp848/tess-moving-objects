import json, subprocess, numpy as np
from pathlib import Path
exec(open('/tmp/claude-0/-home-user-tess-moving-objects/51259a8c-79cc-5301-b59d-85c325f2489d/scratchpad/nulls_run.py').read().split("FF={}")[0].replace("part=sys.argv[1]","part='claims'"))
L=lambda n:(lambda f: json.load(open(f)) if f.exists() else {})(OUT/f'nulls_{n}.json')
c,k,e,x=map(L,('claims','known','empty','extra'))
for q,n,hx in (('A1_S23','s23a',729.4),('A23_S2','s2',582.6),('A25_S1','s1',682.3),('A1_S50','s50',1306.5),('A23_S29','s29',962.8),('A25_S28','s28',756.5)):
    r=c.get(q+'_reversed_list')
    if r is None: continue
    P=rec(*REC[n]); a,b=r['rows']; z=c[q]['recorded_z']; v=P['rev']
    r.update(before_cuts_on_chip=len(v),before_cuts_as_high=sum(h['z']>=z for h in v),before_cuts_as_high_in_rows=sum(h['z']>=z and a<=h['y']<b for h in v),before_cuts_top=max(h['z'] for h in v) if v else None,before_cuts_top_in_rows=max((h['z'] for h in v if a<=h['y']<b),default=None))
    print(q,r)
P=[p for a in e.values() for p in a['places']]; n=len(P)
o=dict(what='tools/nulls.py: tests 1 to 3, 24 December 2026',choices=dict(near_px=4,bins=3,box_px=100,n_raw=4000,n_best=2000,scatter='plain standard deviation of the raw z of wrong orbits',areas='10 areas, two per strip, 20 places each, shared list of local bests per area'),
 test1=dict(n=n,raw_under_001=sum(p['raw_chance']<.01 for p in P),best_under_001=sum(p['best_chance']<.01 for p in P),raw_under_005=sum(p['raw_chance']<.05 for p in P),best_under_005=sum(p['best_chance']<.05 for p in P),min_n_best=min(p['n_best'] for p in P),areas=e),test2=k,test3=c,extra_after_a_look=x)
print({q:v for q,v in o['test1'].items() if q!='areas'}); json.dump(o,open(OUT/'nulls.json','w'),indent=1,default=float)
for s in (k,c,x):
    for q,r in s.items():
        if 'raw' in r: print(q,'rec',round(r['recorded_z'],2),'z',round(r['z'],2),'sd',round(r['raw']['sd'],3),'mad',round(r['raw']['mad'],3),'in sd',round(r['raw']['claim_in_sd'],2),r['raw']['as_high'],'own sd',round(r['own_orbit_moved']['sd'],3),round(r['own_orbit_moved']['claim_in_sd'],2),'best',r.get('best') and (r['best']['n'],round(r['best']['max'],2),round(r['best']['claim'],2),r['best']['as_high'],round(r['best']['chance'],5)))
