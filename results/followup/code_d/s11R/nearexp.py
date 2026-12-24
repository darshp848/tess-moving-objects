"""Legacy viewer and Data Lab chip table: exposures whose CCD holds the predicted place at the time of the exposure, day by day. Lists only."""
from joint import *; from getccd import ccds
P=np.load(D+'post.npy')[:400]; lo,hi,st,mx=[float(x) for x in sys.argv[1:5]]; O,_=orbits(P,[m0+lo,m0+hi]); seen={}; hit={}; allx={}
for d in np.arange(lo,hi+.01,st):
    U=O.seen(*observer(m0+d,'W84'))[0]; m=np.median(U,1); ra,de=[float(v) for v in known.unit2sky(m/np.linalg.norm(m))]; k=(round(ra*10)/10,round(de*10)/10)
    for dx in (-.1,0,.1):
        for dy in (-.1,0,.1):
            q=(round(k[0]+dx,1),round(k[1]+dy,1))
            if q not in seen:
                try: seen[q]=ccds(*q)
                except Exception as e: seen[q]=[]; print('no answer',q)
                for c in seen[q]: allx[c['ref']]=c['mjd']
for ref,t in sorted(allx.items(),key=lambda v:v[1]):
    if lo-1<t-m0<hi+1:
        U=O.seen(*observer(t+45/86400,'W84'))[0]; m=np.median(U,1); ra,de=[float(v) for v in known.unit2sky(m/np.linalg.norm(m))]; c=[x for x in ccds(ra,de) if x['ref']==ref]
        e,n=f.offsets(U,ra,de); print(ref,round(t-m0,3),'place %.5f %.5f'%(ra,de),'region 95% half "',np.percentile(np.hypot(e,n),95).round(1),'ON' if c else 'not on a CCD at the middle',c[:1])
