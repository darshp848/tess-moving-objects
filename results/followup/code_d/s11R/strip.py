"""Legacy viewer: exposures of other seasons that hold allowed orbits at their own time. Lists only. strip.py d0 d1 step"""
from joint import *; from getccd import ccds; from concurrent.futures import ThreadPoolExecutor
P=np.load(D+'post.npy')[:400]; lo,hi,st=map(float,sys.argv[1:4]); O,_=orbits(P,[m0+lo,m0+hi]); cells=set(); C_={}
def sky(t): return known.unit2sky(O.seen(*observer(t,'W84'))[0])
for d in np.arange(lo,hi+.1,st):
    r,q=sky(m0+d)
    for a,b in zip(r,q): cells.add((round(a/.2),round(b/.15)))
print('places asked',len(cells),flush=True); ex={}
def one(c):
    try: return c,ccds(c[0]*.2,c[1]*.15)
    except Exception: return c,None
bad=0
with ThreadPoolExecutor(4) as p:
    for c,L in p.map(one,sorted(cells)):
        if L is None: bad+=1; continue
        for x in L:
            if lo<=x['mjd']-m0<=hi: ex.setdefault(x['ref'],dict(x,cells=[]))['cells'].append((c[0]*.2,c[1]*.15))
out=[]
for ref,x in ex.items():
    r,q=sky(x['mjd']+x['exp']/2/86400); s=np.zeros(len(r),bool)
    for a,b in x['cells']: s|=(np.abs((r-a)*np.cos(np.radians(b)))<.1)&(np.abs(q-b)<.08)
    if s.sum(): out.append((round(x['mjd']-m0,3),ref,x['filt'],x['exp'],round(float(s.mean()),3)))
print('no answer',bad,'exposures that hold allowed orbits',len(out)); [print(*o) for o in sorted(out)]
