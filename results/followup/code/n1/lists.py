"""Archive exposures that may hold N1. lists.py ORBIT.json OUT.json MJD0 MJD1 cadc|legacy"""
from lib import *
from search import followup as f; import re
x,c,ep=load(sys.argv[1]); lo,hi=map(float,sys.argv[3:5]); X=draw(x,c,200)
class C:
    T0=2400000.5+(lo+hi)/2; O=orbit.Orbits(X,np.full(200,ep),min(lo+2400000.5,ep)-40,max(hi+2400000.5,ep)+40,h=8.)
    def at(s,m,site=None): j,o=observer(m,site); return s.O.seen(float(j),o)[0]
    def middle(s,m,site=None): r,d=known.unit2sky(s.at(m,site)[:,:1]); return float(r[0]),float(d[0]),0,0
c_=C()
if sys.argv[5]=='cadc':
    L,bad=f.cadc_list(c_,(hi-lo)/2)
    for r in L: print(r['archive'],r['instrument'],r['image'],r['filt'],round(r['mjd'],3),Time(r['mjd'],format='mjd').iso[:10],r['exptime'],r['public'],r['share'])
else:
    out={}; bad=[]; seen={}; cells={}
    for m in np.arange(lo,hi,2.):                       # viewer pages at places along the uncertainty line, every 0.12 deg
        U=c_.at(m); a,b=known.unit2sky(U); o=np.argsort(a); g=U[:,o]; pick=[0]
        for i in range(200):
            if np.degrees(np.arccos(min(1,g[:,i]@g[:,pick[-1]])))>.12: pick.append(i)
        for i in pick: cells.setdefault((round(float(a[o][i])*8)/8,round(float(b[o][i])*10)/10),[]).append(m)
    def one(k):
        try: return k,f.legacy_at(k[0],k[1],'ls-dr9-north')
        except Exception as e: return k,None
    with ThreadPoolExecutor(4) as p:
        for k,v in p.map(one,cells):
            if v is None: bad.append(k); continue
            for ccd,ref in v:
                t=Time(f'20{ref[4:6]}-{ref[6:8]}-{ref[8:10]}T{ref[11:13]}:{ref[13:15]}:{ref[15:17]}').mjd
                if min(abs(t-m) for m in cells[k])<6: out[ref,ccd]=dict(ref=ref,ccd=ccd,mjd=t,cell=k)
    L=sorted(out.values(),key=lambda r:r['mjd']); print('cells',len(cells),'no page',len(bad),'near in time',len(L)); [print(r) for r in L]
json.dump([L,bad],open(sys.argv[2],'w'),default=str); print('no answer',bad if len(bad)<30 else len(bad))
