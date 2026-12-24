"""peak3 and s17 second-round nights together, exact place, against shifted sets (added after the single nights were known)."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/check_css')
import importlib; m=importlib.import_module("sum") if False else None
exec(open('/home/user/tess-moving-objects/results/archive/check_css/sum.py').read().split('if __name__')[0])
rng=np.random.default_rng(11); g=["2020-04-19","2020-05-18","2021-04-05","2021-04-18"]; b=["2025-03-23","2026-01-14","2026-05-31"]
Z={"peak3 four G96 nights":total("peak3",g,rng),"peak3 three Bok nights":total("peak3",b,rng),"peak3 all seven":total("peak3",g+b,rng),"peak3 without 2025-03-23":total("peak3",g+[b[1],b[2]],rng),"s17 two Bok nights":total("s17",["2026-01-18","2026-02-25"],rng)}
json.dump(Z,open(OUT+"round2_sums.json","w"),indent=1)
for k,v in Z.items(): print(k,{q:v[q] for q in v if q!="list"})
