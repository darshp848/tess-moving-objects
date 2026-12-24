import sys, json, numpy as np
sys.path.insert(0, sys.argv[1]+'/code')
from orbit import *
obs=load()
E0=2457700.5
# independent start: distance grid along first line of sight, velocity from first-to-last chord
def start(rr):
    def los(o): 
        a,d=np.radians(o['ra']),np.radians(o['dec']); return np.array([np.cos(d)*np.cos(a),np.cos(d)*np.sin(a),np.sin(d)])
    p1=obs[0]['o']+rr*los(obs[0]); p2=obs[-1]['o']+rr*los(obs[-1]); v=(p2-p1)/(obs[-1]['jd']-obs[0]['jd'])
    return np.concatenate([p1+v*(E0-obs[0]['jd']),v])
best=None
for rr in [20,30,40,55,80]:
    try:
        x,cov,r=fit(obs,E0,start(rr))
        chi=np.sum((r/0.1)**2); print('start r',rr,'-> chi2(0.1")',round(chi,2),'rms',round(np.sqrt(np.mean(r**2)),3),'helio r',round(elements(x,E0)[5],3),flush=True)
        if best is None or chi<best[0]: best=(chi,x)
    except Exception as ex: print('start',rr,'failed',ex)
x=best[1]
EP=2458855.5
f=propagate(x,E0,[EP]); xe=f(EP)
xe,cov,r=fit(obs,EP,xe)
print('residuals arcsec (E,N):')
for o,a,b in zip(obs,r[0::2],r[1::2]): print('  %-28s %+.3f %+.3f'%(o['name'],a,b))
chi=np.sum((r/0.1)**2); rms=np.sqrt(np.mean(r**2)); print('chi2 at 0.1" =',round(chi,2),'for 24 numbers, 18 dof; rms',round(rms,3))
el,er=el_err(xe,cov,EP)
A=json.load(open('/home/user/tess-moving-objects/identity2/results/A13_orbit_final.json'))
print('state at',EP,xe.tolist()); print('author state',A['state']); print('diff', (xe-np.array(A['state'])).tolist()); print('sigma state',np.sqrt(np.diag(cov)).tolist())
for n,v,s in zip(['a','e','i','node','q','r'],el,er): print(f'  {n}: mine {v:.5f} +- {s:.5f}   author {A["elements"][n]}')
# TESS predictions
tess={2458855.694:(np.array([2.442449999970473E-04,-4.364664717926718E-04,3.230718788861037E-05]),117.9592,40.8395),
      2459593.384:(np.array([1.775495979830639E-05,-7.312473618892993E-04,-3.336348727936315E-05]),122.5895,40.1618)}
def pred(state,ep,jd,o):
    f=propagate(state,ep,[jd]); return np.array(radec(f,jd,o)[:2])
out={'state':xe.tolist(),'epoch':EP,'elements':el.tolist(),'el_err':er.tolist(),'rms':rms,'chi2':chi}
for jd,(tp,ra0,de0) in tess.items():
    for lab,o in (('TESS',earth(jd)+tp),('geocentre',earth(jd))):
        p=pred(xe,EP,jd,o)
        J=np.zeros((2,6))
        for k in range(6):
            d=np.zeros(6); d[k]=1e-5 if k<3 else 1e-8
            J[:,k]=(pred(xe+d,EP,jd,o)-pred(xe-d,EP,jd,o))/(2*d[k])
        J[0]*=np.cos(np.radians(de0)); C=J@cov@J.T*3600**2
        dE=(p[0]-ra0)*np.cos(np.radians(de0))*3600; dN=(p[1]-de0)*3600
        print(f'TESS epoch {jd} observer {lab}: pred RA {p[0]:.5f} Dec {p[1]:.5f}; minus stated: dE {dE:+.2f}" dN {dN:+.2f}" total {np.hypot(dE,dN):.2f}"; 1-sigma from ground-only fit {np.sqrt(C[0,0]):.2f} x {np.sqrt(C[1,1]):.2f}" (at 0.1" per coordinate)')
        out[f'{jd}_{lab}']=[float(dE),float(dN),float(np.sqrt(C[0,0])),float(np.sqrt(C[1,1]))]
# author's orbit at TESS
for jd,(tp,ra0,de0) in tess.items():
    p=pred(np.array(A['state']),A['epoch'],jd,earth(jd)+tp); print('author orbit, my integrator, TESS',jd,': dE %+.2f dN %+.2f'%((p[0]-ra0)*np.cos(np.radians(de0))*3600,(p[1]-de0)*3600))
ra=resid(np.array(A['state']),A['epoch'],obs); print('author orbit through my integrator: max |resid| at 12 places',round(np.abs(ra).max(),3))
# leave one night out
nights=sorted(set(o['night'] for o in obs)); loo=[]
for n in nights:
    keep=[o for o in obs if o['night']!=n]; out_=[o for o in obs if o['night']==n]
    xl,cl,rl=fit(keep,EP,xe)
    rr=resid(xl,EP,out_)
    f=propagate(xl,EP,[o['jd'] for o in out_])
    # prediction sigma
    def pp(s): return resid(s,EP,out_[:1])
    J=np.zeros((2,6))
    for k in range(6):
        d=np.zeros(6); d[k]=1e-5 if k<3 else 1e-8
        J[:,k]=(pp(xl+d)-pp(xl-d))/(2*d[k])
    C=J@cl@J.T
    print('leave out night MJD',n,[o['name'] for o in out_],'predicted-minus-measured (E,N) arcsec:',np.round(rr,3).tolist(),'pred 1-sigma',np.round(np.sqrt(np.diag(C)),3).tolist(),flush=True)
    loo.append([n,np.round(rr,3).tolist(),np.sqrt(np.diag(C)).tolist()])
out['loo']=loo; json.dump(out,open(sys.argv[1]+'/orbit_ground_only.json','w'),indent=1)
