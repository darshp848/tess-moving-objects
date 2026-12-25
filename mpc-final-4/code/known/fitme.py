import sys,json,numpy as np,core,ours
f=sys.argv[1]; S,j=ours.data(f); fr,p,c,ok,V=ours.solve(S); X=core.tostate(p,fr.F,fr.o0); R=ours.psv(f)
json.dump({'A35':dict(state=X.tolist(),epoch=fr.t0,p=p.tolist(),F=fr.F.tolist(),o0=fr.o0.tolist(),cov=V.tolist(),el={a:float(b) for a,b in core.elements(X,fr.t0).items()})},open(sys.argv[2],'w'))
json.dump({'A35':dict(positions=[dict(utc_mid=r['obsTime'],stn=r['stn'],ra_deg=float(r['ra']),dec_deg=float(r['dec']),mag=r['mag'],band=r['band']) for r in R])},open(sys.argv[3],'w'))
print(ok,c,2*len(j)-6,core.elements(X,fr.t0))
