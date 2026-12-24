"""ZTF image list for a date range along an orbit. zlist.py ORBIT.json OUT.json MJD0 MJD1"""
from lib import *
from scipy.interpolate import CubicSpline
x,c,ep=load(sys.argv[1]); lo,hi=map(float,sys.argv[3:5]); g=np.arange(lo-4,hi+8,3.); r,d=sky(x[None],ep,g,h=8.); a,b=CubicSpline(g,np.unwrap(r[:,0],period=360)),CubicSpline(g,d[:,0])
def pl(m): return float(a(m))%360,float(b(m))
s=lambda m:known.sun_state(m+2400000.5)[0][0]-known.eph()[0,3].compute(m+2400000.5)/known.AU
L,bad=ztf_list(pl,lo,hi); json.dump([L,bad],open(sys.argv[2],'w')); print(sys.argv[2][-20:],len(L),'images, no answer',bad,'deep enough',sum(r['maglim']>=20 for r in L),{y:sum(1 for r in L if Time(r['mjd'],format='mjd').strftime('%Y-%m')==y) for y in sorted({Time(r['mjd'],format='mjd').strftime('%Y-%m') for r in L})})
