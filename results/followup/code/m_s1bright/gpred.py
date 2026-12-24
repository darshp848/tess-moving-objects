"""Orbit G2 (24 Sep left out), and predicted places for all listed DECam exposures; which have the place on a chip of the DR10 list. Metadata only."""
from fit2 import *; import dec
from concurrent.futures import ThreadPoolExecutor
R=[r for r in json.load(open(D+'out/cenF.json')) if 'ra' in r and '170924' not in r['image']]
A=[(r['mjd'],'decam',float(r['ra']),float(r['dec']),float(np.hypot(r['err'],.1))) for r in R]
F=Joint(add=A,shift=30.); p,c,cov=solve(F); P=draws(F,p,cov,widen=1.5); X=F.state(P); m=len(F.sg); r=F.res(p,raw=True)[0]; print('G2 chi2 %.1f for %d numbers'%(c,2*m-6),{k:(round(float(v[0]),4),round(float(v.std()),4)) for k,v in elements(X).items()}); print(' TESS residuals RA',r[:m-len(A)].round(1),'Dec',r[m:2*m-len(A)].round(1)); np.savez(D+'out/cloudG2.npz',P=P,X=X,T0=T0)
for k,q in enumerate(R): print('  ',q['image'],q['band'],'residual E %.2f N %.2f'%(r[m-len(A)+k],r[2*m-len(A)+k]))
L=[(x['mjd']+x['exptime']/172800,x['image'][:17],x['filt'][:1],x['exptime']) for x in json.load(open(D+'out/ssois_all.json')) if x['archive']=='decam']; print(len(L),'DECam exposures'); done={r['image'] for r in json.load(open(D+'out/cenF.json'))}
mj=np.array([l[0] for l in L]); a,d=sky(X[:300],mj,'decam'); a=np.asarray(a); d=np.asarray(d)
def ask(k):
    ra,de=float(a[0,k]),float(d[0,k])
    for t in range(3):
        try: return [(c_,e_) for c_,e_ in dec.exps(ra,de)]
        except Exception as e: err=e
    return None
u=sorted(range(len(L)),key=lambda k:mj[k]); grp={}
for k in u: grp.setdefault((round(float(a[0,k]),2),round(float(d[0,k]),2)),[]).append(k)
with ThreadPoolExecutor(3) as ex: ans=dict(zip(u,ex.map(ask,u)))
out=[]; fail=0
for k in u:
    if ans[k] is None: fail+=1; continue
    ch=[c_ for c_,e_ in ans[k] if e_==L[k][1]]
    if ch:
        cd=np.cos(np.radians(d[0,k])); x=((a[:,k]-a[0,k]+180)%360-180)*cd*3600; y=(d[:,k]-d[0,k])*3600; s=np.sqrt(np.linalg.eigvalsh(np.cov(x,y))); out.append(dict(image=L[k][1],band=L[k][2],mjd=float(mj[k]),exp=L[k][3],ra=float(a[0,k]),dec=float(d[0,k]),sd=s.tolist(),chips=ch,seen=L[k][1] in done,others=[e_ for c_,e_ in ans[k] if e_[4:10]!=L[k][1][4:10]])); print(L[k][1],L[k][2],'%.0f s'%L[k][3],'RA %.5f Dec %.5f sd %.2f x %.2f'%(a[0,k],d[0,k],*s),ch,'SEEN' if L[k][1] in done else 'new','other nights there',len(out[-1]['others']))
print('list not answered for',fail); json.dump(out,open(D+'out/predG.json','w'),indent=0)
