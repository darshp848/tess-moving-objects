# time-scale check: known objects of the same field through the same route as the unknown one
from orb import *; import orb
sys.path.insert(0,W+'../../../../../../home/user/tess-moving-objects/tools/b'); sys.path.insert(0,'/home/user/tess-moving-objects/tools/b')
import archives as AR, peak_check as PC
F=json.load(open(W+'known.json'))['fwd']; R=json.load(open(W+'s2res.json')); ds=np.array([-40,-25,-15,-8,0,8,15,25,33.]); m0=58367.32
def setup(k):
    global_=orb; u=known.sky2unit(np.array(k['ra']),np.array(k['dec'])).T; tb=np.array(k['btjd']); ts=tb.copy()
    for _ in range(3): ts=tb-(known.tess(2)(ts)*u).sum(1)/C
    orb.T0=float(ts[4]); orb.J0=orb.T0+2457000; orb.R0=known.tess(2)(orb.T0); orb.V0=known.tess(2)(orb.T0,1); orb.n0=u[4]; orb.e0=np.cross([0,0,1.],u[4]); orb.e0/=np.linalg.norm(orb.e0); orb.q0=np.cross(orb.n0,orb.e0)
    return [(t,r,d,4.,'tess') for t,r,d in zip(ts,k['ra'],k['dec'])]
for id_,name,dist in (('fwd x1475 y532','2018 PR175',7.3),('fwd x171 y420','2018 RR2',6.8),('fwd x1410 y378','2020 RR5',12.6),('fwd x1068 y127','2019 TG3',9.3),('fwd x1545 y1356',None,6.4)):
    r=[q for q in F if q['id']==id_][0]; D=setup(r['track']); x=np.zeros(6); x[4]=np.log(dist); x,Cv,a,b,c=fit(D,x,fix=[5]); s=sky(x[None],[obs(m0+d,'geo') for d in ds],4.)[:,:,0]
    h=[p for p in R['peaks']['fwd'] if abs(p['x']-r['x'])<1 and abs(p['y']-r['y'])<1][0]
    O,_=PC.orbits(2,1,3,h['x'],h['y'],h['vx'],h['vy'],R['tref'],dmin=h['delta']*.98,dmax=h['delta']*1.02,n=3); el_=O[len(O)//2][1]; B=np.array(AR.ephem(el_,m0+ds)[:2]).T
    cd=np.cos(np.radians(s[:,1])); of=lambda p,q:np.c_[(p[:,0]-q[:,0])*cd,p[:,1]-q[:,1]]*3600
    v=np.array([(s[5,0]-s[3,0])*cd[4],s[5,1]-s[3,1]]); v/=np.hypot(*v); print('==',id_,name,'delta fit %.2f chi2 %.1f'%(np.exp(x[4]),c))
    if name:
        j=AR.jpl_radec(name,list(m0+ds),center='500@399')[:,:2]; e=of(s,j); eb=of(B,j)
        print('  mine minus JPL, along motion',(e@v).round(1),'across',(e@[-v[1],v[0]]).round(1)); print('  B route minus JPL, along',(eb@v).round(1),'across',(eb@[-v[1],v[0]]).round(1))
    else: e=of(B,s); print('  B route minus mine, along',(e@v).round(1),'across',(e@[-v[1],v[0]]).round(1))
