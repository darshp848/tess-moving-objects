import sys,json,os,time
from core import *
from scipy.stats import chi2
REP=sys.argv[1]; ref=json.load(open(sys.argv[2]))['objects']; out={}
def solve(ob,ep):
    # grow the arc: best start on the densest early season, then all
    o=np.argsort(ob.jd); best=None
    def sect(lo,hi): return ob.sub((ob.jd>=lo)&(ob.jd<=hi))
    spans=[]
    for w in (30,200,400,800,1500):
        for j in ob.jd[o]:
            m=(ob.jd>=j)&(ob.jd<=j+w); spans.append((len(set(np.floor(ob.jd[m]))),np.ptp(ob.jd[m]),j,w))
    # first piece: spans over at least 3 nights if there is one
    cand=[s for s in spans if s[0]>=3 and s[1]>=2 and s[1]<800] or [s for s in spans if s[0]>=2 and s[1]>=1]
    cand=sorted(cand,key=lambda s:(-min(s[0],4),s[1]))[:3]
    for nn,sp,j,w in cand:
        a=sect(j,j+w)
        for y,e,d in grid_start(a,None):
            lo,hi=j,j+w; f=fit(y,e,a,h=4,itmax=12,lam=1e-2); ok=True
            while True:
                rest=ob.jd[(ob.jd<lo)|(ob.jd>hi)]
                if len(rest)==0: break
                # add the nearest outside night
                gap=np.where(rest<lo,lo-rest,rest-hi); k=rest[np.argmin(gap)]; lo=min(lo,k-.5); hi=max(hi,k+.5)
                s=sect(lo,hi); f=fit(f['y'],e,s,h=4,itmax=12,lam=1e-4)
                if not np.isfinite(f['c']) or f['c']>1e7*s.n: ok=False; break
            if ok:
                f=fit(f['y'],e,ob,h=4,itmax=30)
                if best is None or f['c']<best['c']: best=f
            if best and best['c']<3*(2*ob.n): break
        if best and best['c']<3*(2*ob.n): break
    return best
for k in sys.argv[3].split(','):
    t=time.time(); fn=REP+('/signal3_positions.psv' if k=='A1' else '/mpc-final/TMOA%02d.psv'%int(k[1:]))
    ob=psv_obs(read_psv(fn)); R=ref.get('TMOA%02d'%int(k[1:])); ep=R['epoch_jd_tdb'] if R else 2458000.5
    f=solve(ob,ep); y=move(f['y'],f['ep'],ep); f=fit(y,ep,ob,h=2,itmax=20,tol=1e-6,lam=1e-8)
    el=elements(f['y'],ep); P=np.random.default_rng(1).multivariate_normal(f['y'],f['cov'],400,method='svd'); E=[elements(p,ep) for p in P]
    sg={x:float(np.std([e[x] for e in E])) for x in ('a','e','i','q')}
    dof=2*ob.n-6; w=f['r']/np.concatenate([ob.sr,ob.sd])
    jd=np.array([2461437.5]); tt,o,_=observer(jd,['500']); T=Traj(f['y'],ep,ob.tt.min()-60,2461500.); p=np.degrees(radec(T.tab,T.t0,T.h,tt,o,sun(tt)))[0]
    d=dict(state=f['y'].tolist(),cov=f['cov'].tolist(),epoch=ep,n=ob.n,chi2=f['c'],dof=dof,p=float(chi2.sf(f['c'],dof)),maxsig=float(abs(w).max()),conv=f['conv'],el=el,sig=sg,place2027=p.tolist())
    print(k,ob.n,'chi2 %.2f/%d'%(f['c'],dof),'max %.2f'%d['maxsig'],{x:round(float(v),6) for x,v in el.items()},{x:float('%.2g'%v) for x,v in sg.items()},p,'%.0fs'%(time.time()-t))
    if R:
        s=R['splits']; d['dsig']={x:(el[x]-s[n])/s['sigma'][n] for x,n in (('a','a_au'),('e','e'),('i','i_deg'),('q','q_au'))}; d['chi2_lead']=s['chi2']
        print('   lead chi2',s['chi2'],'diff in their sigma',{x:round(v,2) for x,v in d['dsig'].items()},'place',R['place_2027_02_01'])
    out[k]=d; sys.stdout.flush()
json.dump(out,open(HERE+'/ours.json','w'),indent=0,default=float)
