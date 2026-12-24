"""Add measured places to an orbit with covariance (iterated linear update). update.py IN.json OUT.json PTS.json   Prints residuals before and after."""
from lib import *
x0,c0,ep=load(sys.argv[1]); pts=json.load(open(sys.argv[3])); obs=[observer(p['mjd'],p['site']) for p in pts]; s=np.sqrt(np.diag(c0)); lo=min([ep]+[float(o[0]) for o in obs])-20; hi=max([ep]+[float(o[0]) for o in obs])+20
def res(X):
    O=orbit.Orbits(X,np.full(len(X),ep),lo,hi,h=4.); out=[]
    for (j,o),p in zip(obs,pts): r,d=known.unit2sky(O.seen(float(j),o)[0]); e,n=off(p['ra'],p['dec'],r,d); out+=[e/p['err'],n/p['err']]
    return np.array(out).T
w,V=np.linalg.eigh(c0/np.outer(s,s)); B=(V*np.sqrt(np.maximum(w,1e-14)))*s[:,None]; z=np.zeros(6); h=.3; r0=res(np.vstack([x0,x0]))[0]
for it in range(12):
    X=np.vstack([z]+[z+h*q for q in np.eye(6)]+[z-h*q for q in np.eye(6)]); Q=res(x0+X@B.T); J=((Q[1:7]-Q[7:])/2/h).T; H=J.T@J+np.eye(6); dz=np.linalg.solve(H,-(J.T@Q[0]+z)); z=z+dz; h=max(.02,h/3)
    if np.abs(dz).max()<1e-4: break
x=x0+B@z; cov=B@np.linalg.inv(H)@B.T; r=res(np.vstack([x,x]))[0]; el0=lambda V_:orbit.elements(V_[:,:3]-known.sun_state(ep)[0][0],V_[:,3:]-known.sun_state(ep)[1][0]); D=draw(x,cov,2000); el=el0(D); f=lambda v:[[round(float(a*p['err']),2),round(float(b*p['err']),2)] for a,b,p in zip(v[::2],v[1::2],pts)]
j=dict(what=os.path.basename(sys.argv[1])+f' + {len(pts)} measured places',epoch_jd_tdb=ep,bary_icrf_state_au_auday=x.tolist(),cov=cov.tolist(),chi2_points=round(float(r@r),2),chi2_prior=round(float(z@z),2),numbers=2*len(pts),residuals_before_arcsec=f(r0),residuals_arcsec=f(r),elements_helio_j2000={k:[round(float(v[0]),5),round(float(v.std()),5)] for k,v in el.items()}); json.dump(j,open(sys.argv[2],'w'),indent=1); print({k:v for k,v in j.items() if k!='cov' and 'state' not in k})
