"""Reviewer's known-object check: elements and places. MPCORB, Distant.txt, DAILY.DAT, supp.json, supplement tables."""
import gzip,sys,json,csv,numpy as np; sys.path.insert(0,'/home/user/data/fu/review_s7/code'); import rorb as R
from astropy.time import Time
W='/home/user/data/fu/review_s7/'; E=np.load(W+'eph_geo.npy')
ME=dict(a=41.601,e=0.1276,i=18.473,node=237.467,peri=181.43); MB=dict(a=41.7535,e=0.13072,i=18.449,node=237.317,peri=182.31)
def unpack_epoch(p):
    c={'I':1800,'J':1900,'K':2000}[p[0]]+int(p[1:3]); f=lambda ch: int(ch) if ch.isdigit() else ord(ch)-55; return Time(f'{c}-{f(p[3]):02d}-{f(p[4]):02d}').jd
def mpcorb(fn):
    op=gzip.open if fn.endswith('.gz') else open; out=[]; started=not fn.endswith('MPCORB.DAT.gz')
    with op(fn,'rt',errors='replace') as f:
        for l in f:
            if not started:
                started=l.startswith('-----'); continue
            if len(l)<103: continue
            try: a=float(l[92:103]); 
            except ValueError: continue
            if a<20 and a>0: 
                e=float(l[70:79]); 
                if a*(1+e)<28: continue
            try: out.append((l[166:194].strip() or l[:7],unpack_epoch(l[20:25]),float(l[26:35]),float(l[37:46]),float(l[48:57]),float(l[59:68]),float(l[70:79]),a,l[8:13].strip()))
            except Exception as ex: pass
    return out
def kepler_radec(rows,jd):
    """two-body heliocentric places seen from the geocentre (no perturbations): good to arcminutes over some years"""
    n=np.array([r[1:8] for r in rows],float); ep,M0,w,O,i,e,a=n.T; ok=(a>0)&(e<1); M=np.radians(M0)+0.01720209895*a.clip(1e-3)**-1.5*(jd-ep); Ecc=M.copy()
    for _ in range(60): Ecc=Ecc-(Ecc-e*np.sin(Ecc)-M)/(1-e*np.cos(Ecc))
    x=a*(np.cos(Ecc)-e); y=a*np.sqrt(np.clip(1-e*e,0,1))*np.sin(Ecc); w,O,i=map(np.radians,(w,O,i))
    X=(np.cos(O)*np.cos(w)-np.sin(O)*np.sin(w)*np.cos(i))*x+(-np.cos(O)*np.sin(w)-np.sin(O)*np.cos(w)*np.cos(i))*y
    Y=(np.sin(O)*np.cos(w)+np.cos(O)*np.sin(w)*np.cos(i))*x+(-np.sin(O)*np.sin(w)+np.cos(O)*np.cos(w)*np.cos(i))*y; Z=np.sin(i)*(np.sin(w)*x+np.cos(w)*y)
    eps=np.radians(84381.448/3600); p=np.array([X,Y*np.cos(eps)-Z*np.sin(eps),Y*np.sin(eps)+Z*np.cos(eps)])
    earth=R.body(3,jd)+R.K[3,399].compute(jd)/R.AU-R.body(10,jd); q=p-earth[:,None]; d=np.linalg.norm(q,axis=0); return np.degrees(np.arctan2(q[1],q[0]))%360,np.degrees(np.arcsin(q[2]/d)),d,ok
def sep(r1,d1,r2,d2): return np.degrees(np.arccos(np.clip(np.sin(np.radians(d1))*np.sin(np.radians(d2))+np.cos(np.radians(d1))*np.cos(np.radians(d2))*np.cos(np.radians(r1-r2)),-1,1)))
def dang(a,b): return abs((a-b+180)%360-180)
for fn in ('/home/user/data/mpc/MPCORB.DAT.gz','/home/user/data/mpc/Distant.txt','/home/user/data/mpc/DAILY.DAT'):
    rows=mpcorb(fn); print('\n==',fn.split('/')[-1],'orbits kept (a>=20 or Q>=28):',len(rows))
    # elements: wide box
    c=[r for r in rows if abs(r[5]-ME['i'])<2.0 and dang(r[4],ME['node'])<6 and abs(r[7]-ME['a'])<6]
    print(' elements within 6 au in a, 2 deg in i, 6 deg in node:',[(r[0],'a %.2f e %.3f i %.2f node %.2f peri %.2f'%(r[7],r[6],r[5],r[4],r[3])) for r in c])
    # pole distance (orbit plane) below 1.5 deg, any a
    pol=lambda i,O: np.array([np.sin(np.radians(i))*np.sin(np.radians(O)),-np.sin(np.radians(i))*np.cos(np.radians(O)),np.cos(np.radians(i))]); p0=pol(ME['i'],ME['node'])
    c=[(float(np.degrees(np.arccos(np.clip(pol(r[5],r[4])@p0,-1,1)))),r) for r in rows]; c=sorted([x for x in c if x[0]<1.5],key=lambda x:x[0])
    print(' same orbit plane within 1.5 deg (any a):',[(r[0],'pole %.2f deg a %.2f e %.3f i %.2f node %.2f'%(d,r[7],r[6],r[5],r[4])) for d,r in c])
    for date in ('2015-01-10','2017-11-13','2019-01-20','2021-01-25','2024-01-30','2026-12-24'):
        jd=Time(date).jd; k=np.argmin(abs(E[:,0]-(jd-2400000.5))); ra,de,d,ok=kepler_radec(rows,jd); s=sep(ra,de,E[k,1],E[k,2]); o=np.argsort(s)[:3]
        print(' ',date,'my place %.3f %+.3f; nearest:'%(E[k,1],E[k,2]),[(rows[j][0],'%.2f deg'%s[j],'dist %.1f au'%d[j],'a %.1f i %.1f'%(rows[j][7],rows[j][5])) for j in o],'| within 1 deg:',int((s<1).sum()))
# supplement
S=json.load(open('/home/user/data/supp.json')); print('\n== supp.json',len(S))
c=[r for r in S if r.get('i') is not None and abs(r['i']-ME['i'])<2 and r.get('node') is not None and dang(r['node'],ME['node'])<6]; print(' i within 2, node within 6:',c)
c=[r for r in S if r.get('i') is not None and abs(r['i']-ME['i'])<1.0 and r.get('a') and abs(r['a']-ME['a'])<3 and r.get('node') is None]; print(' no node given, a within 3, i within 1:',c)
import glob
for fn in glob.glob('/home/user/data/supp/*.csv'):
    rd=list(csv.DictReader(open(fn,errors='replace'))); n=0
    for r in rd:
        g=lambda *ks: next((float(r[k]) for k in ks if k in r and r[k] not in ('',None)),None)
        try: a,i,O,e,w=g('a_au','a'),g('i_deg','i'),g('node_deg','node'),g('e'),g('peri_deg','argp_deg')
        except ValueError: continue
        if i is None: continue
        n+=1
        if abs(i-ME['i'])<2 and (O is None or dang(O,ME['node'])<6) and (a is None or abs(a-ME['a'])<6): print('  MATCH BOX',fn.split('/')[-1],list(r.values())[:3],'a',a,'e',e,'i',i,'node',O,'peri',w)
    print(' ',fn.split('/')[-1],'rows with elements',n,'of',len(rd))
