"""Check of the element errors: places moved by their errors 40 times and fitted again. usage: mc.py de440s.bsp OUTDIR"""
import sys,json,numpy as np; from orbit import *
D=sys.argv[2]; rng=np.random.default_rng(3); out={}
for o,f in(("P","measured.json"),("Q","measured.json"),("T","measured_T.json")):
    M=sorted([m for m in json.load(open(f"{D}/{f}"))["measurements"] if m["object"]==o and m["use"]],key=lambda m:m["mid_mjd_utc"]); F=Fit(M); p,*_=F.fit(1/20.,prior=True); p,*_=F.fit(None,p0=p); r0,d0=F.ra.copy(),F.de.copy(); L=[]
    for k in range(40):
        F.ra=r0+rng.normal(size=len(r0))*F.e[:,0]/206264.806/np.cos(d0); F.de=d0+rng.normal(size=len(r0))*F.e[:,1]/206264.806; L.append(F.elements(F.fit(None,p0=p.copy())[0]))
    out[o]={k:float(np.std([l[k] for l in L])) for k in L[0]}; print(o,{k:float("%.3g"%v) for k,v in out[o].items()},flush=True)
json.dump(out,open(D+"/mc.json","w"),indent=1)
