from gc_ import *; from search import geom,load; from astropy.io import fits; from types import SimpleNamespace; from scipy.stats import chi2
d10=json.load(open(D9+'s10.json')); h10=min(d10['peaks']['fwd'],key=lambda p:abs(p['x']-629.95)+abs(p['y']-773.1)); print({k:h10[k] for k in ('x','y','vx','vy','delta','z','tx','ty')})
H=known.field(10,1,1); W=known.wcs_of(H); t=np.linspace(H['t0']+.5,H['t1']-.5,9); obs=geom.observer(np.array(t)); T_=geom.Tile(W,h10['tx']+128,h10['ty']+128,t,obs,d10['tref']); Q=T_.path(h10['delta'],h10['va'],h10['vb'])+[h10['x'],h10['y']]; sky=W.all_pix2world(Q,0); print('S10 path ends px',Q[[0,-1]].round(1).tolist(),'saved',h10['ends'],'sky',sky[[0,4,8]].round(4).tolist())
def track10():
    O=known.tess(10); u=np.array([known.sky2unit(a,b).ravel() for a,b in sky]); n=u[4]/np.linalg.norm(u[4]); return t-O(t)@n/orbit.C,u,O
if __name__=='__main__':
    f1=pickle.load(open(D9+'a1.pkl','rb'))
    for nm,ob in (('TESS S10 + S37 only',[]),('TESS S10 + S37 + DECam pair',OBS)):
        m=J('X',[track10()],obs=ob,sig=10.); f=m.fit(f1['p']) if ob else min((m.fit(p) for p in [f1['p']]+[S['p'][k] for k in np.argsort((m.res(S['p'])**2).sum(1))[:3]]),key=lambda q:q['chi']); n=36+2*len(ob); print('==',nm,'chi2 %.1f for %d numbers, p %.3f'%(f['chi'],n,chi2.sf(f['chi'],n-6)),el(f),flush=True)
        print('   TESS residuals rms arcsec S37 %s S10 %s'%((f['r'][:18].reshape(-1,2)*10).std(0).round(1),(f['r'][18:36].reshape(-1,2)*10).std(0).round(1)))
        if not ob:
            for o,(ra,de,V,w) in zip(OBS,pred(f,[x[0] for x in OBS],.2)): e=np.array([(o[1]-ra)*np.cos(np.radians(de)),o[2]-de])*3600; print('   DECam %.4f measured minus predicted from TESS alone: E %.1f N %.1f arcsec, 1 sigma %.1f x %.1f, chi2 %.1f'%(o[0],*e,w[1],w[0],e@np.linalg.inv(V)@e),flush=True)
        else: pickle.dump({k:f[k] for k in ('p','C','fr','el','chi')},open(D9+'a2.pkl','wb'))
