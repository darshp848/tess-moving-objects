import json,sys,core,ours,numpy as np
g={}
for k,f in (('A6',sys.argv[1]),('A7',sys.argv[2])):
    S,j=ours.data(f); fr,p,c,ok,V=ours.solve(S); g[k]=dict(state=core.tostate(p,fr.F,fr.o0).tolist(),epoch=fr.t0); print(k,ok,c)
json.dump(g,open(sys.argv[3],'w'))
