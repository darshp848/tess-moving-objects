import sys; sys.path.insert(0,'.')
import search,requests,numpy as np,re,time
from search import orbit,known
from search.known import sky2pix,wcs_of
from concurrent.futures import ThreadPoolExecutor
obj={'VS2':'84922;','WD81':'2010 WD81;','Chaos':'19521;','RW137':'2018 RW137;','XV50':'470443;','PO175':'2018 PO175;','BX15':'2019 BX15;','XZ5':'2026 XZ5;','Makemake':'136472;'}
m=known.mids(); S=sorted(m)
def eph(n):
    out=[]
    for k in range(0,len(S),40):
        T=' '.join(f"'{m[s]:.3f}'" for s in S[k:k+40])
        r=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=dict(format='text',COMMAND=f"'{obj[n]}'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'OBSERVER'",CENTER="'500@399'",TLIST=T,TLIST_TYPE="'JD'",QUANTITIES="'1'",ANG_FORMAT="'DEG'",CSV_FORMAT="'YES'"),timeout=60).text
        for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n'): q=l.split(','); out.append((float(q[3]),float(q[4])))
    return n,out
E=dict(map(eph,obj)); import collections; res=collections.defaultdict(list)
def chk(j):
    s,c,k=j
    try: w=wcs_of(known.field(s,c,k))
    except Exception as e: return []
    o=[]
    for n in E:
        a,d=E[n][S.index(s)]; r0,d0=w.wcs.crval
        if np.cos(np.deg2rad(d-d0))<.9 or np.cos(np.deg2rad(d))*np.cos(np.deg2rad(d0))*np.cos(np.deg2rad(a-r0))+np.sin(np.deg2rad(d))*np.sin(np.deg2rad(d0))<np.cos(np.deg2rad(17)): continue
        x,y=sky2pix(w,np.array([a]),np.array([d]))
        if 40<x[0]<2007 and 40<y[0]<2007: o.append((n,j,int(x[0]),int(y[0])))
    return o
J=[(s,c,k) for s in S for c in (1,2) for k in (1,2,3,4) if s<=100]
with ThreadPoolExecutor(8) as p:
    for r in p.map(chk,J):
        for n,j,x,y in r: res[n].append(f'{j[0]}/{j[1]}-{j[2]}({x},{y})')
for n in res: print(n,res[n])
