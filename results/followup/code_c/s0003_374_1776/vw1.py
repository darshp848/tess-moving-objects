"""All viewer exposures that hold the predicted place, 1 day steps, July to February of 2013 to 2021."""
from fit6 import *; import tst,json; from concurrent.futures import ThreadPoolExecutor
z=np.load(orb.W+'fit2.npz'); T=np.concatenate([np.arange(orb.Time(f'{y}-07-05').mjd,orb.Time(f'{y+1}-02-25').mjd,1.) for y in range(2012,2023)]); s=orb.sky(z['p'][None],[orb.obs(t,'decam') for t in T])[:,:,0]
def mj(k): y=k[4:]; return orb.Time(f'20{y[:2]}-{y[2:4]}-{y[4:6]}T{y[7:9]}:{y[9:11]}:{y[11:13]}').mjd+45/86400
M={};c={};bad=0
def g(a):
    try: return a[0],tst.lst(a[1],a[2])
    except Exception: return a[0],None
with ThreadPoolExecutor(5) as ex:
    for t,L in ex.map(g,[(t,q[0],q[1]) for t,q in zip(T,s)]):
        if L is None: bad+=1; continue
        for l in L:
            if l[1] not in M: M[l[1]]=mj(l[1])
            if abs(M[l[1]]-t)<1.6: c[l[1]]=l[2]
print('queries',len(T),'failed',bad,'near',len(c)); out=[]
ks=sorted(c)
for k,o in zip(ks,pr(z['p'],z['C'],[M[k] for k in ks])):
    h=[q[0] for q in (g((0,o[0],o[1]))[1] or []) if q[1]==k]
    if h: v=o[2]; out.append(dict(image=k,band=c[k],mjd=M[k],chip=h[0],ra=o[0],dec=o[1],cov=[v[0,0],v[0,1],v[1,1]])); print(k,c[k],'%.5f'%M[k],h[0],'%.6f %.6f'%o[:2],'cov %.3f %.3f %.3f'%(v[0,0],v[0,1],v[1,1]),'sd %.2f %.2f'%(v[0,0]**.5,v[1,1]**.5),flush=True)
json.dump(out,open(orb.W+'vw1.json','w'))
