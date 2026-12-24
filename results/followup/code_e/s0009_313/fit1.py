from d0 import *; import joint,inspect,nbody,datetime
l.ALL={'X':('s0009_1_1',313.4,9)}; c.SIG=10.
s=inspect.getsource(joint.J).replace('100 * np.maximum(b - .98, 0)','100 * np.maximum(b - 1.2, 0)').replace('.5 * P[:, 5]','.1 * P[:, 5]'); exec(s,joint.__dict__); J=joint.__dict__['J']; S=pickle.load(open(D9+'cloud.pkl','rb'))
def fit(obs,n=6,p0=None):
    m=J('X',[],obs=obs,sig=10.); f=m.fit(p0) if p0 is not None else m.best(S,n=n)[0]; f['m']=m; return f
def draws(f,n=300): return np.r_[f['p'][None],np.random.default_rng(1).multivariate_normal(f['p'],f['C'],n)]
def el(f): X=orbit.elements(*f['g'].state(draws(f))); return {a:(round(f['el'][a],3),*[round(float(x),3) for x in np.nanpercentile(X[a],[2.5,97.5])]) for a in ('a','e','i','q','node','peri','r')}
def pred(f,mj,ex=.2,site=None):
    Sp=orbit.pack(f['fr'],draws(f),np.zeros(1)); O=orbit.Orbits(Sp['bary'],Sp['jd'],min(min(mj)+2400000.5,Sp['jd'].min())-5,max(max(mj)+2400000.5,Sp['jd'].max())+5); o=[]
    for m in mj: ra,de=known.unit2sky(O.seen(T0(m),np.asarray((site or l.site)(T0(m))))[0]); cd=np.cos(np.radians(de[0])); V=np.cov(np.array([(ra[1:]-ra[0])*cd,de[1:]-de[0]])*3600)+ex**2*np.eye(2); o.append((float(ra[0]),float(de[0]),V,np.sqrt(np.linalg.eigvalsh(V))))
    return o
def show(f,obs): print('chi2 %.1f for %d numbers (TESS part %.1f)'%(f['chi'],18+2*len(obs),(f['r'][:18]**2).sum()),el(f)); print('  ground residuals, sigma',f['r'][18:-2].reshape(-1,2).round(1).tolist(),flush=True)
OBS=[(58511.1645,154.56198,-16.49434,.15),(58512.1182,154.52103,-16.49750,.2),(58512.1189,154.52100,-16.49742,.2)]
if __name__=='__main__':
    f=fit(OBS,1); show(f,OBS); N=[('c4d_190216_023302 i',58530.1068),('c4d_190223_050929 z',58537.2152),('c4d_190223_051043 z',58537.2161),('c4d_190223_054222 z',58537.2381),('c4d_190223_054347 z',58537.2390),('c4d_190126_080828 z',58509.3399),('c4d_190606_230807 g',58640.9645)]
    for (n,m),(ra,de,V,w) in zip(N,pred(f,[x[1] for x in N])): print(n,'RA %.5f Dec %.5f  1 sigma %.2f x %.2f arcsec'%(ra,de,w[1],w[0]),flush=True)
