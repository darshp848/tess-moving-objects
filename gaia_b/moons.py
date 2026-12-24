"""Outer moons of the giant planets: they move like objects at 5 to 30 au and are in no small-body catalogue.
build: moons.py build moons.npz          (JPL Horizons, barycentric states every 6 h, moons brighter than about V 21.5)
match: Moons('moons.npz').match(jd_tdb, u_ecliptic(n,3), gaia_ecliptic(n,3)) -> name, largest offset in arcsec
Used by identify.py."""
import sys,os,time,urllib.request,urllib.parse,numpy as np
from concurrent.futures import ThreadPoolExecutor
L={501:'Io',502:'Europa',503:'Ganymede',504:'Callisto',506:'Himalia',507:'Elara',508:'Pasiphae',509:'Sinope',510:'Lysithea',511:'Carme',512:'Ananke',513:'Leda',517:'Callirrhoe',518:'Themisto',606:'Titan',607:'Hyperion',608:'Iapetus',609:'Phoebe',626:'Albiorix',629:'Siarnaq',620:'Paaliaq',619:'Ymir',622:'Ijiraq',621:'Tarvos',624:'Kiviuq',701:'Ariel',702:'Umbriel',703:'Titania',704:'Oberon',716:'Caliban',717:'Sycorax',801:'Triton',802:'Nereid',599:'Jupiter',699:'Saturn',799:'Uranus',899:'Neptune',999:'Pluto',901:'Charon'}
def get(c):
    A=[]
    for a,b in (('2014-07-20','2016-06-01'),('2016-06-01','2018-04-01'),('2018-04-01','2020-02-05')):
        p=dict(format='text',COMMAND=f"'{c}'",OBJ_DATA='NO',EPHEM_TYPE='VECTORS',VEC_TABLE='2',CSV_FORMAT='YES',CENTER="'500@0'",OUT_UNITS="'AU-D'",START_TIME=f"'{a}'",STOP_TIME=f"'{b}'",STEP_SIZE="'6h'")
        for k in range(8):
            try:
                t=urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?'+urllib.parse.urlencode(p),timeout=100).read().decode();s=t[t.index('$$SOE')+6:t.index('$$EOE')];break
            except Exception as e: time.sleep(3+4*k);s=None
        if s is None: return None
        A.append(np.array([[float(l.split(',')[i]) for i in(0,2,3,4,5,6,7)] for l in s.strip().split('\n')]))
    A=np.concatenate(A);return A[np.unique(A[:,0],return_index=True)[1]]
class Moons:
    def __init__(s,f): z=np.load(f);s.t0=float(z['t0']);s.x=z['x'];s.name=z['name']
    def match(s,jd,u,R):
        jd,u,R=np.asarray(jd),np.asarray(u),np.asarray(R);best=('',9e9)
        for q in range(len(s.name)):
            tau=0.
            for _ in range(3):
                f=(jd-tau-s.t0)/.25;i=np.clip(np.floor(f).astype(int),0,s.x.shape[1]-2);w=(f-i)[:,None];a=s.x[q,i];b=s.x[q,i+1];p=(2*w**3-3*w**2+1)*a[:,:3]+(w**3-2*w**2+w)*.25*a[:,3:]+(3*w**2-2*w**3)*b[:,:3]+(w**3-w**2)*.25*b[:,3:]-R;d=np.linalg.norm(p,axis=1);tau=d/173.1446
            o=float((np.linalg.norm(p/d[:,None]-u,axis=1)*206264.806).max())
            if o<best[1]: best=(str(s.name[q]),o)
        return best
if __name__=='__main__':
    if sys.argv[1]=='build':
        with ThreadPoolExecutor(3) as e: A=list(e.map(get,L))
        ok=[i for i,a in enumerate(A) if a is not None];n=[list(L.values())[i] for i in ok];print('missing',[v for i,v in enumerate(L.values()) if i not in ok]);np.savez(sys.argv[2],t0=A[ok[0]][0,0],x=np.stack([A[i][:,1:] for i in ok]),name=np.array(n));print(len(n),A[ok[0]].shape)
