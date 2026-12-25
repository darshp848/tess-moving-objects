"""Control of JPL's two-pass question for numbered asteroids: the same question at the Horizons place of the listed asteroid nearest to ours; it must come back. jpl_plant.py POS OUT INDEX:NUMBER..."""
import sys,json,time
src=open(sys.path[0]+'/jpl_ctl.py').read(); a=sys.argv[1:]; sys.argv=['x',a[0],a[2],a[1]]; b=open(sys.path[0]+'/jpl_first.py').read().split('\nfor n in IDX:')[0]; exec(b); exec(src[src.index('def two('):src.index('\nfor p in A:')]); o={}
for z in a[3:]:
    n,num=z.split(':'); p=A[int(n)]; d=p['utc_mid']; v=hz(num,d,p['stn']); L=two(d,p['stn'],v[0],v[1],.055,**{'sb-kind':'a','sb-ns':'n'}); o[d]=dict(asteroid=num,returned=None if L is None else [q for q in L if num in q[0]]); print(d,num,o[d],flush=True); json.dump(o,open(a[1],'w'),indent=1)
