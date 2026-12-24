"""Match blind search peaks to injections. usage: recovery.py INJ.json PEAKS.json THRESHOLD"""
import sys,json,numpy as np
I=json.load(open(sys.argv[1]))['src']; P=[p for t in json.load(open(sys.argv[2]))['tiles'] for p in t['peaks']]; thr=float(sys.argv[3]); rows=[]
for s in I:
    c=[p for p in P if p['sn']>=thr and np.hypot(p['x']-s['px'],p['y']-s['py'])<=4 and abs(p['rate']-s['rate'])<=.6]
    rows.append((s['mag'],s['rate'],max([p['sn'] for p in c],default=0)))
a=np.array(rows); print('found',(a[:,2]>0).sum(),'of',len(a),'at S/N >=',thr)
for lo,hi in [(6,10),(10,14),(14,18)]:
    q=a[(a[:,1]>=lo)&(a[:,1]<hi)]; print(f'{lo}-{hi} px/day:',' '.join(f'T{m:.1f}-{m+.5:.1f} {(q[(q[:,0]>=m)&(q[:,0]<m+.5),2]>0).sum()}/{((q[:,0]>=m)&(q[:,0]<m+.5)).sum()}' for m in np.arange(19.5,22.5,.5)))
