"""vw.py CLOUD MJD0 MJD1: viewer exposures whose chips hold part of the cloud at their own time (5 or 9 places along the cloud)."""
import orb,tst,sys,json,numpy as np; from concurrent.futures import ThreadPoolExecutor
P=np.load(orb.W+sys.argv[1]); P=P[:300]; a0,a1=map(float,sys.argv[2:4]); qs=np.linspace(.03,.97,int(sys.argv[4]) if len(sys.argv)>4 else 7)
T=np.arange(a0,a1,3.); S=orb.sky(P,[orb.obs(t,'decam') for t in T]); 
order=np.argsort(S[len(T)//2,0]); idx=order[(qs*(len(P)-1)).astype(int)]
def mj(k): y=k[4:]; return orb.Time(f'20{y[:2]}-{y[2:4]}-{y[4:6]}T{y[7:9]}:{y[9:11]}:{y[11:13]}').mjd+45/86400
ex=ThreadPoolExecutor(4); M={}
jobs=[(t,S[i,0,j],S[i,1,j]) for i,t in enumerate(T) for j in idx]; 
def g(a):
    try: return a[0],tst.lst(a[1],a[2])
    except Exception as x: return a[0],None
bad=0; c={}
for t,L in ex.map(g,jobs):
    if L is None: bad+=1; continue
    for l in L:
        if l[1] not in M: M[l[1]]=mj(l[1])
        if abs(M[l[1]]-t)<2: c[l[1]]=l[2]
print('queries',len(jobs),'failed',bad,'near in time',len(c),flush=True)
ks=sorted(c); S2=orb.sky(P,[orb.obs(M[k],'decam') for k in ks]) if ks else []; out=[]
for k,s in zip(ks,S2):
    h=list(ex.map(lambda j:next((q[0] for q in (g((0,s[0,j],s[1,j]))[1] or []) if q[1]==k),None),idx)); m=np.median(s,1)
    if any(h): out.append(dict(image=k,band=c[k],mjd=M[k],chips=sorted({x for x in h if x}),share=sum(x is not None for x in h)/len(h),ra=m[0],dec=m[1],sdE=float(s[0].std()*3600),sdN=float(s[1].std()*3600))); o=out[-1]; print(k,o['band'],'%.4f'%o['mjd'],o['chips'],'share %.2f'%o['share'],'%.4f %.4f sd %.0f %.0f'%(m[0],m[1],o['sdE'],o['sdN']),flush=True)
json.dump(out,open(orb.W+f'vw_{int(a0)}.json','w'))
