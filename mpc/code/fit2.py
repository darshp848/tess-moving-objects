"""Lead's own orbit fit to the positions of one file (code 2, or the final list): fit2.py OBJ [code2|final]. Ground only, W84, light time, DE440s. Prints elements, residuals, rms and the largest miss of a night left out."""
import sys,json,numpy as np,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/known'); from path import *
from scipy.optimize import least_squares; from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as u
k,m=sys.argv[1],(sys.argv+['code2'])[2]; R=os.path.dirname(os.path.abspath(__file__))+'/../'; p=[q for q in json.load(open(R+('code2/' if m=='code2' else '')+k+'.json'))['positions'] if q['sn']>=5]; x0,t0=states()[k]; x0=np.array(x0)
lon,c,s=np.radians(289.193580),.865572,-.499793; L=EarthLocation.from_geocentric(*(6378.137*np.array([c*np.cos(lon),c*np.sin(lon),s])*u.km)); T=Time([q['utc_mid'].rstrip('Z') for q in p],scale='utc'); jd=T.tdb.jd; ob=np.array([pos(399,j)+L.get_gcrs_posvel(t)[0].xyz.to_value(u.au) for j,t in zip(jd,T)])
ra,de,sr,sd=[np.array([q[n] for q in p],float) for n in('ra_deg','dec_deg','rms_ra','rms_dec')]; cd=np.cos(np.radians(de))
def off(x,ii):
    a,b=min(jd.min(),t0)-3,max(jd.max(),t0)+3; F=solve_ivp(f,(t0,b),x,method='DOP853',rtol=1e-12,atol=1e-14,dense_output=True).sol; B=solve_ivp(f,(t0,a),x,method='DOP853',rtol=1e-12,atol=1e-14,dense_output=True).sol; o=[]
    for i in ii:
        lt=.2
        for _ in range(4): t=jd[i]-lt; d=(F if t>=t0 else B)(t)[:3]-ob[i]; lt=np.linalg.norm(d)/C
        o.append(((ra[i]-np.degrees(np.arctan2(d[1],d[0]))%360)*cd[i]*3600,(de[i]-np.degrees(np.arcsin(d[2]/np.linalg.norm(d))))*3600))
    return np.array(o)
def fit(ii,x=x0): z=least_squares(lambda y:(off(y,ii)/np.c_[sr,sd][ii]).ravel(),x,x_scale=[1e-3]*3+[1e-6]*3,diff_step=1e-6,xtol=1e-12,ftol=1e-9); return z
A=np.arange(len(p)); z=fit(A); r=off(z.x,A); n=np.array([str(t)[:10] for t in T.isot]); cv=np.linalg.pinv(z.jac.T@z.jac); E=elements(z.x,t0); g=[elements(y,t0) for y in np.random.default_rng(1).multivariate_normal(z.x,cv,200)]
print(k,m,len(p),'positions',len(set(n)),'nights chi2 %.1f for %d - 6; rms %.3f arcsec per axis'%(2*z.cost,2*len(p),np.sqrt((r**2).mean()))); print({a:'%.4f +- %.4f'%(b,np.std([q[a] for q in g])) for a,b in E.items()})
for q,(a,b),e1,e2 in zip(p,r,sr,sd): print('  ',q['image'],q['band'],'%+.3f %+.3f'%(a,b),'(%.1f %.1f sigma)'%(a/e1,b/e2))
if len(set(n))>3:
    for d in sorted(set(n)): y=fit(A[n!=d],z.x); o=off(y.x,A[n==d]); print('   left out',d,'miss %+.2f %+.2f'%tuple(o[np.argmax(np.hypot(*o.T))]))
