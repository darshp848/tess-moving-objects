S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
import sys,json,pickle,numpy as np; sys.path[:0]=['/home/user/tess-moving-objects',S+'tools/b']
from search import orbit,known; from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as U
SITE=dict(cfht=(-155.4689,19.8253,4204),decam=(-70.8065,-30.1690,2207),hsc=(-155.4761,19.8255,4139),ps1=(-156.2569,20.7082,3055),ztf=(-116.863,33.356,1712))
h,P=pickle.load(open(S+'j3.pkl','rb')); T0=2457000+P['t0']; fr=P['frame']; ch=P['chain']; mu=np.median(ch,0); Lc=np.linalg.cholesky(np.cov(ch.T))
def obs(mj,site): t=Time(mj,format='mjd',scale='utc'); l=SITE[site]; jd=t.tdb.jd; return jd,known.eph()[0,3].compute(jd)/known.AU+known.eph()[3,399].compute(jd)/known.AU+EarthLocation.from_geodetic(l[0]*U.deg,l[1]*U.deg,l[2]*U.m).get_gcrs_posvel(t)[0].xyz.to_value(U.au)
def sky(p,ep):
    q=orbit.pack(fr,p,np.zeros(len(p))); j=[e[0] for e in ep]; O=orbit.Orbits(q['bary'],q['jd'],min(min(j),q['jd'].min())-20,max(max(j),q['jd'].max())+20,h=4.); return np.array([known.unit2sky(O.seen(a,b)[0]) for a,b in ep])      # epochs,2,n
def fit(D,wprior=.5,it=12):
    """D: list of (mjd mid, ra, dec, sigma arcsec, site). Gaussian prior from the TESS chain, widened by 1/wprior."""
    ep=[obs(d[0],d[4]) for d in D]; ra,de,sg=[np.array([d[i] for d in D]) for i in (1,2,3)]; c=np.cos(np.radians(de))
    def res(X):
        s=sky(mu+X@Lc.T,ep); return np.concatenate([((s[:,0]-ra[:,None])*c[:,None]*3600/sg[:,None]),((s[:,1]-de[:,None])*3600/sg[:,None]),wprior*X.T])
    x=np.zeros(6); lam=1e-3; r=res(x[None])[:,0]
    for _ in range(it):
        J=(res(x+np.eye(6)*1e-3)-r[:,None])/1e-3; A=J.T@J; g=J.T@r
        for _ in range(8):
            y=x-np.linalg.solve(A+lam*np.diag(np.diag(A)),g); ry=res(y[None])[:,0]
            if ry@ry<r@r: x,r,lam=y,ry,lam/10; break
            lam*=8
        else: break
    J=(res(x+np.eye(6)*1e-4)-r[:,None])/1e-4; C=np.linalg.inv(J.T@J); n=len(D); return x,C,r[:n]*sg,r[n:2*n]*sg,float((r[:2*n]**2).sum())
def draw(x,C,n=300,seed=0): return mu+(np.random.default_rng(seed).multivariate_normal(x,C,n))@Lc.T
def show(p):
    e=orbit.pack(fr,p,np.zeros(len(p)))['el']; return {k:'%.3f +- %.3f'%(np.median(v),np.std(v)) for k,v in e.items()}
N=json.load(open(S+'cf2.json')); D=[(N[d]['mjd'],N[d]['L'][0]['ra'],N[d]['L'][0]['dec'],.25,'cfht') for d in ('80','102')]
X={x['image'][:17]:x for x in json.load(open(S+'dec3.json'))}; m=lambda k:X[k]['mjd']+X[k]['exptime']/2/86400
F=(m('c4d_210220_090216'),200.53772,22.16663,.12,'decam'); J1=(m('c4d_210601_010217'),198.80092,22.69747,.15,'decam'); J2=(m('c4d_210601_010557'),198.80089,22.69741,.15,'decam')
if __name__=='__main__':
    def rep(l,d): x,C,a,b,c2=fit(d); print(l,'chi2 %.1f for %d numbers'%(c2,2*len(d)),'residuals arcsec E',a.round(2),'N',b.round(2)); p=draw(x,C); print('   ',show(p)); return x,C
    def test(l,d,t):
        x,C=rep(l,d); s=sky(np.r_[(mu+Lc@x)[None],draw(x,C)],[obs(t[0],t[4])])[0]; c=np.cos(np.radians(t[2])); e=np.array([(s[0]-t[1])*c*3600,(s[1]-t[2])*3600]); cv=np.cov(e[:,1:])+np.eye(2)*t[3]**2; q=e[:,0]@np.linalg.solve(cv,e[:,0]); print('    prediction minus measured E,N %.2f %.2f, predicted sd %.2f %.2f, chi2 (2) %.2f p %.3f'%(*e[:,0],*e[:,1:].std(1),q,np.exp(-q/2)))
    test('CFHT -> Feb 2021',D,F); test('CFHT -> Jun 2021',D,J1); test('CFHT+Feb -> Jun',D+[F],J1); test('CFHT+Jun -> Feb',D+[J1,J2],F); test('Feb+Jun -> CFHT 80',[F,J1,J2],D[0]); test('Feb+Jun -> CFHT 102',[F,J1,J2],D[1])
    x,C=rep('all',D+[F,J1,J2]); pickle.dump((x,C),open(S+'fit3.pkl','wb')); p=draw(x,C)
    s=sky((mu+Lc@x)[None],[obs(t[0],t[4]) for t in (J1,J2)]); print('predicted shift between the June images arcsec E,N',(s[1,0]-s[0,0])*3600*.9225,(s[1,1]-s[0,1])*3600,'minutes',(J2[0]-J1[0])*1440)
    R=json.load(open(S+'j3_ssois.json')); print('further images:')
    for r in R:
        if r['archive'] in ('decam','hsc','cfht','ps1') and not (60<r['day']<120):
            s=sky(p,[obs(r['mjd']+r['exptime']/2/86400,r['archive'])])[0]; r['ra'],r['dec']=float(np.median(s[0])),float(np.median(s[1])); r['sdE'],r['sdN']=float(np.std(s[0])*np.cos(np.radians(r['dec']))*3600),float(np.std(s[1])*3600)
            if r['archive']!='ps1': print(r['archive'],r['image'][:30],round(r['day']),r['filt'][:10],r['exptime'],round(r['ra'],4),round(r['dec'],4),'sd %.1f %.1f'%(r['sdE'],r['sdN']))
    json.dump([r for r in R if 'sdE' in r],open(S+'fur3.json','w'))
