"""Test of orbit.py on JPL Horizons places of a known object seen from W84 (default: 20000 Varuna), 0.05 arcsec noise added.
usage: test_orbit.py de440s.bsp WORK"""
import subprocess,re,json,sys,numpy as np
from targets import T
from astropy.time import Time
W=sys.argv[2]; tm=[]
for o,n,*_ in T:
    if o=="P": m=re.match(r"c4d_(\d\d)(\d\d)(\d\d)_(\d\d)(\d\d)(\d\d)",n).groups(); tm.append(Time("20%s-%s-%sT%s:%s:%s"%m).jd)
tm=sorted(tm)
def hz(**k):
    a=["curl","-s","-G","-m","40","https://ssd.jpl.nasa.gov/api/horizons.api","-d","format=text"]
    for x,y in k.items(): a+=["--data-urlencode",f"{x}='{y}'"]
    return subprocess.run(a,capture_output=True,text=True).stdout
t=hz(COMMAND="20000;",EPHEM_TYPE="OBSERVER",CENTER="W84@399",TLIST=" ".join("%.9f"%x for x in tm),QUANTITIES="1",ANG_FORMAT="DEG",EXTRA_PREC="YES",CSV_FORMAT="YES")
L=[l.split(",") for l in t.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]; rng=np.random.default_rng(1); O=[]
for x,l in zip(tm,L): 
    ra,de=float(l[3]),float(l[4]); O.append(dict(object="V",name="test",band="r",mid_mjd_utc=x-2400000.5,ra=ra+rng.normal()*.05/3600/np.cos(np.radians(de)),dec=de+rng.normal()*.05/3600,err_as=[.05,.05]))
json.dump(dict(measurements=O),open(W+"/test.json","w"))
subprocess.run([sys.executable,"orbit.py",sys.argv[1],W+"/test.json","V",W+"/test_out.json"]); e=json.load(open(W+"/test_out.json"))["epoch_jd_tdb"]
t=hz(COMMAND="20000;",EPHEM_TYPE="ELEMENTS",CENTER="@sun",TLIST="%.3f"%e,OUT_UNITS="AU-D",REF_PLANE="ECLIPTIC"); print(t.split("$$SOE")[1].split("$$EOE")[0])
