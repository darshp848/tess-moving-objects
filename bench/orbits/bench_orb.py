"""One interface to four orbit programs. Each returns barycentric ICRF state (au, au/day), covariance, epoch (JD TDB), chi2.
O1 = our mpc/code/orbit.py (branch mpc-1); O2 = our mpc/code/orb.py (branch mpc-3); FO = find_orb `fo` (GPL, separate program); LA = layup (MIT)."""
import os,sys,json,subprocess,shutil,time,numpy as np,csv
sys.path.insert(0,'/opt/b/orb'); os.chdir('/opt/b/orb'); import o1,o2
from astropy.time import Time
_c=json.load(open('/root/.cache/layup/ObsCodes.json')).get('U90')   # Mayall Telescope, from the Minor Planet Center's list
if _c: o1.STN['U90']=(_c['Longitude'],_c['cos'],_c['sin'])
# Speed only: planet places from a spline table instead of the DE440s file at each step of O1 (checked: under 1e-5 arcsec).
from scipy.interpolate import CubicSpline
_f='/opt/b/orb/k/table.npy'; _t=np.arange(2453000.5,2462000.5,.25)
if not os.path.exists(_f): _e=o1.K[0,3].compute(_t); np.save(_f,(np.array([o1.K[0,10].compute(_t),o1.K[0,1].compute(_t),o1.K[0,2].compute(_t),_e+o1.K[3,399].compute(_t),_e+o1.K[3,301].compute(_t)]+[o1.K[0,i].compute(_t) for i in(4,5,6,7,8,9)])/o1.AU).transpose(2,0,1))
_S=CubicSpline(_t,np.load(_f)); _slow=o1.bodies
if not os.environ.get('SLOW'): o1.bodies=lambda t:_S(t)
EPS=np.radians(84381.448/3600); RX=np.array([[1,0,0],[0,np.cos(EPS),-np.sin(EPS)],[0,np.sin(EPS),np.cos(EPS)]])   # ecliptic -> ICRF
def isot(t): return t if t.endswith('Z') else t+'Z'
def arr(use): return [isot(o['t']) for o in use],np.array([o['ra'] for o in use]),np.array([o['de'] for o in use]),np.array([o['s'] for o in use],float)
def run_o1(use):
    utc,ra,de,sg=arr(use); jd,O=o1.observer(utc,[o.get('stn','W84') for o in use]); ep=float(np.round(np.mean(jd)))+.5; F=o2.Fit([(jd[k],O[k],ra[k],de[k],float(sg[k].mean())) for k in range(len(jd))],ep); best=None
    for d in (15,25,40,60):
        try: r=o1.fit(F.start(d),ep,jd,O,ra,de,sg,nit=15)
        except Exception as e: continue
        if np.isfinite(r[3]) and (best is None or r[3]<best[3]-1e-3): best=r
        if best is not None and best[3]<2*len(use)*2.5: break
    return dict(x=best[0],C=best[1],ep=ep,chi2=best[3])
def run_o2(use):
    utc,ra,de,sg=arr(use); jd,O=o1.observer(utc,[o.get('stn','W84') for o in use]); ep=float(np.round(np.mean(jd)))+.5
    F=o2.Fit([(jd[k],O[k],ra[k],de[k],float(np.sqrt((sg[k]**2).mean()))) for k in range(len(jd))],ep); X,c=F.best(dists=(15,25,40,60)); return dict(x=X,C=F.cov,ep=ep,chi2=c)
def psv(use,name):
    h='permID|trkSub|mode|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat\n'; out='# version=2022\n'
    for st in dict.fromkeys(o.get('stn','W84') for o in use):
        out+=f'# observatory\n! mpcCode {st}\n# submitter\n! name x\n# observers\n! name x\n# measurers\n! name x\n# telescope\n! aperture 4.0\n! design Reflector\n! detector CCD\n'+h+''.join(f"|{name}|CCD|{st}|{isot(o['t'])}|{o['ra']:.7f}|{o['de']:+.7f}|{o['s'][0]:.4f}|{o['s'][1]:.4f}|Gaia3\n" for o in use if o.get('stn','W84')==st)
    return out
def vec(s):
    p,v=o1.K[0,10].compute_and_differentiate(s['ep']); x=np.r_[RX.T@(s['x'][:3]-p/o1.AU),RX.T@(s['x'][3:]-v/o1.AU)]; return f"-v{s['ep']:.6f},"+','.join(f'{z:.12f}' for z in x)+',TDB'
def rough(s,seed=5):
    "a poor starting orbit: distance and speed off by about 1 percent"
    r=np.random.default_rng(seed); x=s['x'].copy(); x[:3]*=1+r.normal(0,.01); x[3:]*=1+r.normal(0,.01,3); return dict(x=x,ep=s['ep'])
def run_fo(use,tag='a',start=None,lim=None):
    H=f'/opt/b/orb/fh_{tag}'; D=f'{H}/.find_orb'
    if not os.path.isdir(D): 
        os.makedirs(D)
        for f in os.listdir('/opt/b/fohome/.find_orb'):
            if f.endswith('440t'): os.symlink('/opt/b/fohome/.find_orb/'+f,D+'/'+f)
            elif f not in('covar.json','total.json','elements.txt','environ.dat'): shutil.copy('/opt/b/fohome/.find_orb/'+f,D+'/'+f)
    for f in ('covar.json','elements.txt','total.json'):
        if os.path.exists(H+'/out/'+f): os.remove(H+'/out/'+f)
    os.makedirs(H+'/out',exist_ok=True); E=open('/home/user/bill-gray/find_orb/environ.def').read(); assert '\nPERTURBERS=0' in E; open(D+'/environ.dat','w').write(E.replace('\nPERTURBERS=0','\nPERTURBERS=7fe').replace('REJECTION_LIMIT=3',f'REJECTION_LIMIT={lim or 3}')); open(D+'/environ.def','w').write(E.replace('\nPERTURBERS=0','\nPERTURBERS=7fe'))
    open(H+'/in.psv','w').write(psv(use,'TMX0001')); subprocess.run(['/opt/b/fo/find_orb/fo',H+'/in.psv','-O','out','-j']+(['-y6'] if lim else [])+(['-oTMX0001',vec(start)] if start else []),env=dict(HOME=H,PATH='/usr/bin:/bin'),cwd=H,capture_output=True,timeout=60)
    q=json.load(open(H+'/out/covar.json')); T=json.load(open(H+'/out/total.json')); T=next(iter(T['objects'].values())); C=np.array(q['covar']); ep=q['epoch']; B=np.zeros((6,6)); B[:3,:3]=RX; B[3:,3:]=RX
    # final state: heliocentric equatorial vector in elements.txt (covar.json holds an earlier step), carried to the covariance's epoch
    L=open(H+'/out/elements.txt').read().splitlines(); i=[k for k,l in enumerate(L) if 'State vector (heliocentric equatorial' in l][0]; e0=float(T['elements']['epoch']); f=lambda l:[float(z) for z in l[1:].split()[:3]]
    p,v=o1.K[0,10].compute_and_differentiate(e0); x=np.r_[np.array(f(L[i+1]))+p/o1.AU,np.array(f(L[i+2]))/1000+v/o1.AU]; x=o1.orbit(x,e0,min(e0,ep)-1,max(e0,ep)+1)(ep)[0]
    return dict(x=x,C=B@C@B.T,ep=ep,chi2=None,used=T['observations']['used'],n=T['observations']['count'],wrms=T['elements'].get('weighted_rms_residual'),el={k:T['elements'][k] for k in ('a','e','i','a sigma','e sigma','epoch') if k in T['elements']})
def layup_all(cases,tag='a',engine='cartesian'):
    """batch, in layup's own environment"""
    f=f'/opt/b/orb/lay_{tag}_in.psv'; rows=[]
    with open(f,'w') as h:
        h.write('provID|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat\n')
        for c in cases:
            for o in c['use']: h.write(f"{c['id']}|{o.get('stn','W84')}|{isot(o['t'])}|{o['ra']:.7f}|{o['de']:.7f}|{o['s'][0]:.4f}|{o['s'][1]:.4f}|Gaia3\n")
    subprocess.run(['/opt/b/lay/bin/python','/opt/b/orb/lay_run.py',f,f'/opt/b/orb/lay_{tag}.json',engine],check=True,capture_output=True,timeout=900); L=json.load(open(f'/opt/b/orb/lay_{tag}.json'))
    return {k:dict(x=np.array(v['x']),C=np.array(v['C']).reshape(6,6),ep=v['ep'],chi2=v['chi2'],flag=v['flag']) for k,v in L.items()}
def places(s,ts):
    """All four solutions are carried to the dates by the same integrator (O1), so only the fits differ."""
    jd,O=o1.observer([isot(t) for t in ts],['W84']*len(ts)); P,V=o1.predict(s['x'],s['C'],s['ep'],jd,O); return P,np.array(V)
def miss(s,ts,truth):
    P,V=places(s,ts); t=np.array(truth); d=o1.diff(P[:,0],P[:,1],t[:,0],t[:,1]); m2=np.array([q@np.linalg.solve(v+1e-10*np.eye(2),q) for q,v in zip(d,V)]); return d,V,m2
