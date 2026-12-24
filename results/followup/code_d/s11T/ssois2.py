"""SSOIS for 40 allowed orbits, 2012 to 2026, all telescopes. Lists only."""
exec(open('ssois.py').read().split("with ThreadPoolExecutor")[0].replace("cloud(300,-1500,2700,8.)","cloud(300,-2500,2790,8.)").replace("'2018 11 01'","'2012 09 01'").replace("'2019 11 15'","'2026 12 20'"))
ok=np.where(np.isfinite(e))[0]; pick=rng.choice(ok,40,replace=False)
with ThreadPoolExecutor(3) as p: R=list(p.map(one,pick))
for j,q in R:
    if isinstance(q,str): print('fail',j,q[:100]); continue
    for x in q: L.setdefault((x['Telescope/Instrument'],re.sub(r'_(ori|ooi|oki|opi|osj|oow|ood).*','',x['Image'].split()[0])),dict(day=round(float(x['MJD'])-m0,2),filt=x['Filter'],exp=x['Exptime'],n=set()))['n'].add(int(j))
print('orbits answered',sum(not isinstance(q,str) for _,q in R)); O_=[dict(tel=k[0],im=k[1],day=v['day'],filt=v['filt'],exp=v['exp'],n=len(v['n'])) for k,v in sorted(L.items(),key=lambda t:t[1]['day'])]; json.dump(O_,open(D+'ssois2.json','w'))
import collections; print(collections.Counter(o['tel'] for o in O_))
for o in O_:
    if abs(o['day'])<800: print(o)
