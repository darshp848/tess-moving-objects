"""Exposure lists of the public viewer at each place -> exp.json."""
import re,json,os,subprocess,sys,time
from targets import T
W=sys.argv[1]; out={}
for o,n,b,c,ra,de in T:
    f=f"{W}/exp/{n}.html"
    if not os.path.exists(f) or os.path.getsize(f)<3000:
        subprocess.run(["curl","-s","-m","50","-A","python-client","-o",f,f"https://www.legacysurvey.org/viewer/exposures/?ra={ra}&dec={de}&layer=ls-dr11"]); time.sleep(.5)
    h=open(f).read()
    L=[]
    for m in re.finditer(r'>decam (\S+) (\d+) (\w+)</a>, ([\d.]+) sec \(x,y ~ (-?\d+),(-?\d+)\).*?(c4d_\d+_\d+)_.*?MJD ([\d.]+)',h,re.S):
        L.append(dict(band=m[1],exp=int(m[2]),ccd=m[3],t=float(m[4]),x=int(m[5]),y=int(m[6]),name=m[7],mjd=float(m[8])))
    out[n]=L
    hit=[e for e in L if e["name"]==n]
    print(o,n,b,c,"n=",len(L),"hit",hit[:1] and {k:hit[0][k] for k in("exp","ccd","t","x","y")})
json.dump(out,open(f"{W}/exp.json","w"))
