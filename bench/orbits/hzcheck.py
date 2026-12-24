"""The integrators against JPL: take JPL's barycentric state of each test object at one date, carry it with ours, compare the places with JPL's. arcsec"""
from bench_orb import *; import urllib.request,urllib.parse
def vecs(des,jd):
    p=dict(format='text',COMMAND=f"'{des};'" if des.isdigit() else f"'DES={des};'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'VECTORS'",CENTER="'500@0'",TLIST=f"'{jd}'",TLIST_TYPE="'JD'",TIME_TYPE="'TDB'",VEC_TABLE="'2'",REF_PLANE="'FRAME'",OUT_UNITS="'AU-D'",CSV_FORMAT="'YES'")
    s=urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?'+urllib.parse.urlencode(p),timeout=60).read().decode(); l=s.split('$$SOE')[1].split('$$EOE')[0].split(','); return np.array([float(x) for x in l[2:8]])
C=json.load(open('cases.json')); seen=set(); W=[]; W2=[]
for c in C:
    if c['des'] in seen: continue
    seen.add(c['des']); x=vecs(c['des'],2457400.5); T_=c['use']+c['left']+c['fut']; ts=[isot(o['t']) for o in T_]; jd,O=o1.observer(ts,['W84']*len(ts)); tr=np.array([o['jpl'] for o in T_])
    P=o1.sky(x,2457400.5,jd,O)[0]; d=np.hypot(*o1.diff(P[:,0],P[:,1],tr[:,0],tr[:,1]).T); T=o2.Traj(x,2457400.5,min(jd)-30,max(jd)+30); ra,de,r=T.sky(jd,O); e=np.hypot(*o1.diff(ra[:,0],de[:,0],tr[:,0],tr[:,1]).T); W.append(d.max()); W2.append(e.max()); print(c['des'],'O1 max %.4f'%d.max(),'O2 max %.4f'%e.max(),flush=True); time.sleep(.3)
print('largest',max(W),max(W2)); json.dump(dict(O1=max(W),O2=max(W2),n=len(W)),open('hzcheck.json','w'))
