# where was each distant catalog object on the day of its last observation, and how far from our orbit then?
import sys,gzip,pickle,numpy as np; sys.path.insert(0,'/home/user/fu')
from search import known, orbit
h,S=pickle.load(open(sys.argv[1],'rb')); q=orbit.pack(S['frame'],S['best'],np.zeros(1)); O=orbit.Orbits(q['bary'],q['jd'],2448500,2461420,h=4.); D='0123456789ABCDEFGHIJKLMNOPQRSTUV'; rows=[]
d=lambda s:(np.datetime64(s)-np.datetime64('2000-01-01')).astype(int)+2451544.5
with gzip.open('/home/user/tess_cache/known/MPCORB.DAT.gz','rt',encoding='latin1') as fh:
    for l in fh:
        if l.startswith('-----'): break
    for l in fh:
        try: M,w,Om,i,e,a=[float(l[p:r]) for p,r in ((26,35),(37,46),(48,57),(59,68),(70,79),(92,103))]; lo=l[194:202]; t=d(f'{lo[:4]}-{lo[4:6]}-{lo[6:8]}')
        except (ValueError,IndexError): continue
        if a*(1+e)<10 or t<2448600: continue
        y={'I':18,'J':19,'K':20}[l[20]]; rows.append((l[166:194].strip() or l[:7],l[105],a,e,i,Om,w,M,d(f'{y}{l[21:23]}-{D.index(l[23]):02}-{D.index(l[24]):02}'),t,l[8:13]))
a,e,i,Om,w,M,ep,t=np.array([r[2:10] for r in rows],float).T; R=np.deg2rad; s=known.sun_state(t)[0]; ob=(known.eph()[0,3].compute(t)[:3]/known.AU).T; p,_=known.kepler_state(a*(1-e),e,R(M)+np.sqrt(known.GMS/a**3)*(t-ep),R(i),R(Om),R(w)); g=p.T+s-ob; r=np.linalg.norm(g,axis=1); U=g/r[:,None]
A=np.array([O.at(x)[:,0] for x in t])-ob; ra=np.linalg.norm(A,axis=1); V=A/ra[:,None]; sep=np.rad2deg(np.arccos(np.clip((U*V).sum(1),-1,1))); k=np.argsort(sep)[:12]; print('orbits with aphelion beyond 10 au',len(rows))
for j in k: print(rows[j][0],'U',rows[j][1],'H',rows[j][10],f'sep {sep[j]:.2f} deg, distance {r[j]:.1f} against {ra[j]:.1f}, a {a[j]:.1f} e {e[j]:.2f} i {i[j]:.1f} node {Om[j]:.1f}, last seen JD {t[j]:.0f}')
