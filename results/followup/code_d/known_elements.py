# known-object check of the refined orbit: every MPC orbit (a(1+e)>4.5) and the supplement, by place at the DECam time and by elements
import sys,gzip,json,numpy as np; sys.path.insert(0,'/home/user/fu')
from search import known
T0=2458495.61553; s=known.sun_state(T0)[0][0]; o=known.eph()[0,3].compute(T0)[:3]/known.AU; D='0123456789ABCDEFGHIJKLMNOPQRSTUV'; rows=[]
with gzip.open('/home/user/tess_cache/known/MPCORB.DAT.gz','rt',encoding='latin1') as fh:
    for l in fh:
        if l.startswith('-----'): break
    for l in fh:
        try: M,w,O,i,e,a=[float(l[p:q]) for p,q in ((26,35),(37,46),(48,57),(59,68),(70,79),(92,103))]
        except ValueError: continue
        if a*(1+e)<4.5: continue
        y={'I':18,'J':19,'K':20}[l[20]]; jd=(np.datetime64(f'{y}{l[21:23]}-{D.index(l[23]):02}-{D.index(l[24]):02}')-np.datetime64('2000-01-01')).astype(int)+2451544.5; rows.append((l[166:194].strip() or l[:7],l[105],a,e,i,O,w,M,jd,l[8:13].strip()))
n0=len(rows)
for r in json.load(open('/home/user/data/supp.json')):
    if None in (r['a'],r['e'],r['i'],r['node'],r['peri']): continue
    rows.append((r['name']+' (reported)','?',r['a'],r['e'],r['i'],r['node'],r['peri'],r['M'] if r['M'] is not None and r['epoch'] else np.nan,r['epoch'] or 0,r['H']))
print('orbits',n0,'supplement',len(rows)-n0)
a,e,i,O,w,M,jd=np.array([r[2:9] for r in rows],float).T; R=np.deg2rad
U0=known.sky2unit(85.970527,11.609588); ok=np.where(np.isfinite(M)&(e<1))[0]
def sky(M,j): p,v=known.kepler_state(a[j]*(1-e[j]),e[j],M,R(i[j]),R(O[j]),R(w[j])); d=p+s[:,None]-o[:,None]; n=np.linalg.norm(d,axis=0); return np.rad2deg(np.arccos(np.clip(U0@(d/n),-1,1))),n
sp,d=sky(R(M[ok])+np.sqrt(known.GMS/a[ok]**3)*(T0-jd[ok]),ok); k=np.argsort(sp)[:12]
print('nearest on the sky at 12 January 2019 (two-body):'); [print(' ',rows[ok[j]][0],'U',rows[ok[j]][1],'H',rows[ok[j]][9],f'sep {sp[j]:.2f} deg, distance {d[j]:.1f}, a {a[ok[j]]:.1f} e {e[ok[j]]:.2f} i {i[ok[j]]:.1f} node {O[ok[j]]:.1f}') for j in k]
g=np.where((a>14)&(a<40)&(np.abs(i-18.956)<2)&(np.abs((O-122.28+180)%360-180)<6))[0]; print('similar a, i, node:'); [print(' ',rows[j][0],'U',rows[j][1],'H',rows[j][9],f'a {a[j]:.2f} e {e[j]:.3f} i {i[j]:.2f} node {O[j]:.2f} peri {w[j]:.1f}', 'sep now', round(float(sky(np.array([R(M[j])+np.sqrt(known.GMS/a[j]**3)*(T0-jd[j])]),np.array([j]))[0][0]),1)) for j in g]
poor=[j for j,r in enumerate(rows) if (r[1] in '6789 ?' or not np.isfinite(M[j])) and e[j]<1]; h=[]
for j in poor:
    x,n=sky(np.linspace(0,2*np.pi,3000),np.full(3000,j)); q=x.argmin()
    if x[q]<.5 and 12<n[q]<14.8: h.append((round(float(x[q]),2),round(float(n[q]),1),rows[j][0],rows[j][1],rows[j][9],round(a[j],1),round(e[j],2),round(i[j],1),round(O[j],1)))
print('poor orbits',len(poor),'passing within 0.5 deg at 12 to 14.8 au:',sorted(h))
