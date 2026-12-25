"""TESS relative to the Earth's center (JPL Horizons, -95 about 399, ICRF, au and au/day, TDB) for the sectors needed only -> tess_geo.npy"""
import requests, numpy as np, sys, time
R=[(2458300,2458370),(2458450,2458615),(2458775,2458860),(2459185,2459325),(2460265,2460330)]
out=[]
for a,b in R:
    q=dict(format='text',COMMAND="'-95'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'VECTORS'",CENTER="'500@399'",START_TIME=f"'JD{a}.0'",STOP_TIME=f"'JD{b}.0'",STEP_SIZE="'30m'",REF_SYSTEM="'ICRF'",REF_PLANE="'FRAME'",OUT_UNITS="'AU-D'",VEC_TABLE="'2'",CSV_FORMAT="'YES'")
    r=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=q,timeout=180);r.raise_for_status();t=r.text
    L=[l for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]
    for l in L: c=l.split(',');out.append([float(c[0])]+[float(x) for x in c[2:8]])
    print(a,b,len(L),flush=True);time.sleep(1)
o=np.array(out);assert (np.diff(o[:,0])>0).all();np.save(sys.argv[1],o)
r=np.linalg.norm(o[:,1:4],axis=1)*149597870.7;print('range km',r.min(),r.max())
