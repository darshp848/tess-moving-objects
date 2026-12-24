"""Is the 68% share really low for O1, or luck? Twelve new noise draws per M and S arc, one date (1 April 2027), O1 only."""
from bench_orb import *; from multiprocessing import Pool
C=[c for c in json.load(open('cases.json')) if c['arc'] in 'MS']
def f(a):
    c,k=a; r=np.random.default_rng([777,k,sum(map(ord,c['id']))]); u=[]
    for o in c['use']: n=r.normal(0,.05,2)/3600; u.append(dict(o,ra=o['jpl'][0]+n[0]/np.cos(np.radians(o['jpl'][1])),de=o['jpl'][1]+n[1],s=[.05,.05]))
    try: s=run_o1(u); d,V,m=miss(s,[c['fut'][1]['t']],[c['fut'][1]['jpl']]); return c['id'],c['arc'],float(m[0]),float(np.sqrt(np.linalg.eigvalsh(V[0])[1])),s['chi2']/(2*len(u)-6)
    except Exception as e: return c['id'],c['arc'],None,None,repr(e)[:60]
if __name__=='__main__':
    R=[]; t=time.time()
    with Pool(3) as p:
        for q in p.imap_unordered(f,[(c,k) for k in range(12) for c in C]):
            R.append(q); 
            if len(R)%50==0: json.dump(R,open('more.json','w')); print(len(R),round(time.time()-t),flush=True)
            if time.time()-t>420: p.terminate(); break
    json.dump(R,open('more.json','w')); m=np.array([q[2] for q in R if q[2] is not None]); n=len(m); print('n',n,'failed',len(R)-n,'in68 %.3f in95 %.3f'%((m<2.2789).mean(),(m<5.9915).mean()),'+-%.3f %.3f'%((.683*.317/n)**.5,(.95*.05/n)**.5))
    for A in 'MS': w=np.array([q[2] for q in R if q[2] is not None and q[1]==A]); print(A,len(w),round((w<2.2789).mean(),3),round((w<5.9915).mean(),3))
