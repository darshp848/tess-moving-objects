import time, numpy as np, cProfile, pstats
from three import joint3 as J, run
F=[(19,1,4),(59,1,4),(59,1,4)]; S=[J.Sector(f) for f in F]; run.W['S']=S; P=run.peaks('')
run.one((P[5],[1],8.2)); pr=cProfile.Profile(); pr.enable(); t=time.time()
for h in P[5:9]: q=run.one((h,list(range(8)),8.2)); print(round(h['z'],2),q['pairs'],q['reach'],round(q['seconds'],2),[(v['set'],round(v['zj'],2)) for v in q['res']][:8],flush=True)
pr.disable(); print(time.time()-t); pstats.Stats(pr).sort_stats('cumtime').print_stats(22)
