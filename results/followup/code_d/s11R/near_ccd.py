import sys; from getdl import *
ref,ra,de=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
with ThreadPoolExecutor(4) as p: R=[r for r in p.map(one,[(ref,e,ra,de) for e in range(1,62)]) if isinstance(r[1],tuple)]
d=sorted((max(-r[1][1],r[1][1]-2046,0)+max(-r[1][2],r[1][2]-4094,0),r) for r in R); print(ref,d[:4],flush=True)
