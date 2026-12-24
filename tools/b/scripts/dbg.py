import sys; sys.path.insert(0,'tools/b')
import ztf_stack as Z, archives as A, numpy as np, concurrent.futures as cf
n,t0=sys.argv[1],float(sys.argv[2]); rows=[x for x in A.exposures_known(n,t0-10,t0+10) if x['archive']=='ztf']
def f(x):
    try: p,q=Z.load(x,x['ra'],x['dec'],60)
    except Exception as e: return x['image'][4:18],x['filt'],str(e)[:50]
    s=p/np.sqrt(np.maximum(q,1e-9)); return x['image'][4:18],x['filt'],round(float(s[60,60]),1),'max3x3',round(float(s[58:63,58:63].max()),1),'mad',round(float(1.48*np.median(abs(s))),2),'mag5',round(25-2.5*np.log10(5/np.sqrt(max(q[60,60],1e-9))),1)
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(f,rows): print(*r)
