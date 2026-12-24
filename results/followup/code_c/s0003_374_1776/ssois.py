import json,archives as A,collections
e=json.load(open('/home/user/work/fu_slow/orbit.json')); el=e['elements_helio_ecl_J2000']; el['epoch']=e['epoch_jd_tdb']-2400000.5; R=[]
for a,b in ((52800,55500),(55500,57000),(57000,58500),(58500,60000),(60000,61398)):
    try: R+=A.exposures(el,a,b)
    except Exception as x: print(a,repr(x)[:120])
print(collections.Counter(r['archive'] for r in R)); json.dump(R,open('/home/user/work/fu_slow/ssois_all.json','w'))
for r in R:
    if r['archive'] in ('decam','cfht','hsc'): print(r['archive'],r['image'][:34],'%.4f'%r['mjd'],r['filt'],r['exptime'],'%.4f %.4f'%(r['ra'],r['dec']))
