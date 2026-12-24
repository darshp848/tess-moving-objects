"""Fit Q's track, light centres and each tracklet. Fast filter first: the linear map of the cloud."""
import pickle; from pk import *; from scipy.stats import chi2 as X2
G=[tuple(g) for g in json.load(open(W+'gQ.json'))]; C=np.load(W+'cloudQ2.npy'); R=pickle.load(open(W+'itq.pkl','rb')); print('tracklets',len(R)); SITE.update(F51=(-156.2569,20.7082,3055),F52=(-156.2569,20.7082,3055),I41=(-116.863,33.356,1712),G96=(-110.7917,32.4433,2789),X05=(-70.7494,-30.2446,2660))
tk={}
for k,o in R.items():
    o.sort(); a,b=o[0],o[-1]
    if len(o)<2 or b[0]-a[0]<.004: continue
    v=np.array([(b[1]-a[1])*np.cos(np.radians(a[2])),b[2]-a[2]])*3600/(b[0]-a[0])
    if np.hypot(*v)<200: tk[k]=(a,b,v)
print('slower than 200 arcsec/day',len(tk))
S={}
def quick(k,sh=(0,0)):
    """chi2-like distance of place and motion from the cloud, 95% level taken loose"""
    a,b,v=tk[k]
    if k not in S: S[k]=sky(C[:250],[obs(a[0],a[4] if a[4] in SITE else 'geo'),obs(b[0],b[4] if b[4] in SITE else 'geo')])
    q=S[k]; c=np.cos(np.radians(a[2])); dt=b[0]-a[0]; F=np.array([(q[0,0]-a[1]-sh[0])*c*3600,(q[0,1]-a[2]-sh[1])*3600,(q[1,0]-q[0,0])*c*3600/dt-v[0],(q[1,1]-q[0,1])*3600/dt-v[1]]); s=.4/dt
    M=np.cov(F)+np.diag([.3,.3,s,s])**2; m=F.mean(1); return float(m@np.linalg.solve(M,m))
Z=sorted((quick(k),k) for k in tk); 
for z,k in Z[:15]: a,b,v=tk[k]; print('%.1f'%z,k,a[4],a[3],'%.4f %.5f %.5f'%a[:3],'motion %.0f %.0f'%tuple(v),'cloud motion %.0f %.0f'%tuple(((S[k][1]-S[k][0]).mean(1)*[np.cos(np.radians(a[2])),1]*3600/(b[0]-a[0]))))
rng=np.random.default_rng(1); ct=[]
for i in range(20): t=rng.uniform(0,2*np.pi); r=rng.uniform(.3,.6); ct.append(sum(quick(k,(r*np.cos(t),r*np.sin(t)))<13.3 for k in tk))
print('passing the quick filter (chi2 4 numbers p 0.01):',sum(z<13.3 for z,_ in Z),'; shifted:',ct)
O=[]
e=els(C)['e']; o_=np.argsort(e)
for z,k in Z:
    if z>30: break
    a,b,v=tk[k]; g=[(x[0],x[1],x[2],.3,x[4] if x[4] in SITE else 'geo') for x in (a,b)]; best=None; q=S[k]; d=np.hypot((q[0,0]-a[1])*.957,q[0,1]-a[2]); 
    for j in np.argsort(d)[:4]:
        try: f=fit(G+g,C[j],quiet=True)
        except Exception: continue
        if best is None or f[2]<best[2]: best=f
    if best is None: continue
    n=4+8+4; E=els(best[0]); print('fit',k,a[3],'chi2 %.1f for %d numbers p %.4f'%(best[2],n,X2.sf(best[2],n-6)),{q:round(float(E[q][0]),3) for q in E}); O.append((k,best))
pickle.dump(O,open(W+'itq_fit.pkl','wb'))
