import sys;sys.path.insert(0,'.')
from search import depth,clean
d=sys.argv[1]
for kn,pc in ((1.,32),(1.5,32),(2.,32),(1.5,24)):
  clean.CFG['fast'].update(knot=kn,npc=pc); r=depth.run(d,'fast',procs=2); print(d,kn,pc,r['sn'],r['by_rate'],r['noise'],flush=True)
