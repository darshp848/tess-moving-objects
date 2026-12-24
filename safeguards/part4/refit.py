"""Part 4: A1 refitted with tree rings (0.02 arcsec, both axes, all places) and chip-edge stretch (0.03 arcsec along detector x).
Detector x points south on DECam (read from the image WCS of 730194-S14, 730195-S14, 1003722-S3: 1 px = 0.0007 E, -0.263 N arcsec), so the edge term goes into Dec.
usage: refit.py peak3_final.json [nsim seed]"""
import json,sys,numpy as np,orbit as O
from scipy.optimize import least_squares; from scipy.stats import chi2 as CH
d=json.load(open(sys.argv[1])); V=d['observations']; g=lambda k:np.array([o[k] for o in V],float); n=len(V)
mj,ra,de,sE,sN,X=(g(k) for k in('mjd_mid_utc','ra_deg','dec_deg','sigma_ra_cosdec_arcsec','sigma_dec_arcsec','x_px')); jd,OB=O.setup(mj); cd=np.cos(np.radians(de)); x0=np.array(d['orbit']['barycentric_icrf_state_au_auday'])
name=[o['image'][4:] for o in V]; ed=np.minimum(X,2046-X); edge={k:ed[i] for i,k in enumerate(name) if ed[i]<180}
def cov(kind):
    C=np.diag(np.r_[sE,sN]**2)
    if kind=='old': return C
    C+=.02**2*np.eye(2*n); use=[k for k in edge if kind!='A' or k!='240401_041621']
    for k in use: i=n+name.index(k); C[i,i]+=.03**2
    if kind=='B': a,b=n+name.index('180314_062626'),n+name.index('180314_062753'); C[a,b]=C[b,a]=.03**2      # one common shift
    return C
def res(x,ra_,de_): p=O.pred(x,jd,OB); return np.r_[(ra_-p[:,0])*cd*3600,(de_-p[:,1])*3600]
def fit(x0,ra_,de_,C):
    W=np.linalg.inv(np.linalg.cholesky(C)); q=least_squares(lambda x:W@res(x,ra_,de_),x0,x_scale=[1e-3]*3+[1e-6]*3,xtol=1e-13,ftol=1e-10,diff_step=1e-6); return q.x,np.linalg.inv(q.jac.T@q.jac),2*q.cost
if len(sys.argv)<3:
    out=dict(edge_images={k:float(v) for k,v in edge.items()}); base=None
    for kind in ('old','A','B'):
        C=cov(kind); x,Cx,c2=fit(x0,ra,de,C); e,s=O.el(x),O.elerr(x,Cx,2000); eb,sb=O.el(x,bary=True),O.elerr(x,Cx,2000,bary=True); r=res(x,ra,de)
        if base is None: base=e,s
        out[kind]=dict(chi2=c2,dof=2*n-6,p=float(CH.sf(c2,2*n-6)),el=e,sig=s,bary=eb,sig_bary=sb,shift_in_old_sigma={k:(e[k]-base[0][k])/base[1][k] for k in e},ratio={k:s[k]/base[1][k] for k in s},state=x.tolist(),cov=Cx.tolist(),
            places=[dict(image=name[i],sig_E=float(np.sqrt(C[i,i])),sig_N=float(np.sqrt(C[n+i,n+i])),res_E=float(r[i]),res_N=float(r[n+i])) for i in range(n)])
        print(kind,'chi2 %.2f of %d, p %.2f'%(c2,2*n-6,out[kind]['p'])); [print('  %-5s %.7f +- %.7f  shift %.2f old sigma, error x %.2f'%(k,e[k],s[k],out[kind]['shift_in_old_sigma'][k],out[kind]['ratio'][k])) for k in ('a','e','i','q','node','peri','M','r')]
        T=O.Time(['2026-12-24T12:00:00','2027-04-10T04:00:00']); j2,o2=O.setup(T.mjd); Z=np.array([O.pred(z,j2,o2) for z in np.random.default_rng(3).multivariate_normal(x,Cx,60)]); out[kind]['pred_sigma_E_N']=[[float(Z[:,j,0].std()*np.cos(np.radians(Z[0,j,1]))*3600),float(Z[:,j,1].std()*3600)] for j in (0,1)]; print('  place error now, April 2027:',np.round(out[kind]['pred_sigma_E_N'],3).tolist(),flush=True)
    json.dump(out,open('refit.json','w'),indent=1)
else:
    N,seed=int(sys.argv[2]),int(sys.argv[3]); R=json.load(open('refit.json'))['B']; xt=np.array(R['state']); C=cov('B'); L=np.linalg.cholesky(C); p=O.pred(xt,jd,OB); et=O.el(xt); rng=np.random.default_rng(seed); f=open(f'sim_{seed}.jsonl','a')
    for m in range(N):
        e=L@rng.normal(size=2*n); x,Cx,c2=fit(xt,p[:,0]+e[:n]/3600/cd,p[:,1]+e[n:]/3600,C); ee,s=O.el(x),O.elerr(x,Cx,300); f.write(json.dumps(dict(chi2=c2,pull={k:(ee[k]-et[k])/s[k] for k in ('a','e','i','q')}))+'\n'); f.flush()
        if m%10==9: print(m+1,flush=True)
