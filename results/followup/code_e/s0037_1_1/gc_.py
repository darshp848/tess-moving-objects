import sys; X0,SEC=1215.6,37
from d0 import *; import joint,inspect,re,pix; pix.D='/root/work/fu37/img/'; from concurrent.futures import ThreadPoolExecutor; import csv,io
l.ALL={'X':('s0037_1_1',X0,37)}; c.SIG=10.
s=inspect.getsource(joint.J).replace('100 * np.maximum(b - .98, 0)','100 * np.maximum(b - 1.0, 0)').replace('.5 * P[:, 5]','.2 * P[:, 5]'); exec(s,joint.__dict__); J=joint.__dict__['J']; S=pickle.load(open(D9+'a_cloud.pkl','rb'))
def fit(obs,p0): return J('X',[],obs=obs,sig=10.).fit(p0)
def draws(f,n=300):
    D_=np.random.default_rng(1).multivariate_normal(f['p'],f['C'],n*3); X,V=f['g'].state(D_); D_=D_[(V**2).sum(1)<2*orbit.GM/np.linalg.norm(X,axis=1)][:n]; return np.r_[f['p'][None],D_]
def el(f): X=orbit.elements(*f['g'].state(draws(f))); return {a:(round(f['el'][a],2),*[round(float(x),2) for x in np.nanpercentile(X[a],[2.5,97.5])]) for a in ('a','e','i','q','node','peri','r')}
def pred(f,mj,ex=.2):
    Sp=orbit.pack(f['fr'],draws(f),np.zeros(1)); O=orbit.Orbits(Sp['bary'],Sp['jd'],min(min(mj)+2400000.5,Sp['jd'].min())-5,max(max(mj)+2400000.5,Sp['jd'].max())+5); o=[]
    for m in mj: ra,de=known.unit2sky(O.seen(T0(m),np.asarray(l.site(T0(m))))[0]); cd=np.cos(np.radians(de[0])); V=np.cov(np.array([(ra[1:]-ra[0])*cd,de[1:]-de[0]])*3600)+ex**2*np.eye(2); o.append((float(ra[0]),float(de[0]),V,np.sqrt(np.linalg.eigvalsh(V))))
    return o
OBS=[(59274.33449,189.34166,-30.44750,.15),(59275.27572,189.31271,-30.44725,.2)]
if __name__=='__main__':
    R=pickle.load(open(D9+'gb.pkl','rb')); f=fit(OBS,R[0][4]); print('chi2 %.1f of 22 numbers'%f['chi'],el(f),flush=True); pickle.dump({k:f[k] for k in ('p','C','fr','el','chi')},open(D9+'a1.pkl','wb'))
    m0=59319.4; G=np.r_[np.arange(m0-430,m0-200,3.),np.arange(m0-150,m0+150,3.),np.arange(m0+230,m0+470,3.)]; Pq=pred(f,G)
    def one(a):
        g,(ra,de,V,w)=a; r=[]
        for o in ((0,0),(.13,0),(-.13,0)):
            try: L=pix.lst(ra+o[0],de+o[1])
            except Exception: continue
            for i,v in L.items():
                m=re.match(r'c4d_(\d\d)(\d\d)(\d\d)_(\d\d)(\d\d)(\d\d)',i); t=Time(f'20{m[1]}-{m[2]}-{m[3]}T{m[4]}:{m[5]}:{m[6]}').mjd
                if abs(t-g)<=1.6: r.append((i,v[2],round(t+.0008,4)))
        return r
    with ThreadPoolExecutor(4) as ex: E_=sorted(set(sum(ex.map(one,zip(G,Pq)),[])),key=lambda x:x[2])
    for x,p in zip(E_,pred(f,[x[2] for x in E_]) if E_ else []): print('PLACE',*x,'RA %.5f Dec %.5f 1 sigma %.1f x %.1f'%(p[0],p[1],p[3][1],p[3][0]),flush=True)
    json.dump(E_,open(D9+'a_ex2.json','w'))
