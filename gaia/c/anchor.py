"""detection curve from anchored objects: G-V offset of an object is set by its detections while predicted G is bright (complete range), then the same object is followed when fainter.
Bright anchor: V<Vlim and >=4 detections with at least 80% detected there."""
import sys;sys.path.insert(0,'code')
from ana2 import *
from scipy.optimize import minimize
def prep(bs,vlim=20.3,nmin=4):
    d=load(bs);q=d[d.seen&d.obs&d.good&(d.kind!='comet')&(d.pch<.02)].copy();q['rev']=q.ob/21600e9
    top=np.where(q.fov==0,.2755,.4062);u=(top-q.ac)/.0990;f=u-np.floor(u);q['row']=np.floor(u)+1;q['fr']=f
    q=q[(q.row>=1)&(q.row<=7)]
    a=q[q.V<vlim];g=a.groupby('sp');s=pd.DataFrame(dict(n=g.det.sum(),fr_=g.det.mean(),off=a[a.det].assign(o=a.G-a.V+np.where(a.fov==0,-.035,.035)).groupby('sp').o.median()))
    s=s[(s.n>=nmin)&(s.fr_>=.75)];q=q.join(s[['off']],on='sp',how='inner');q['Gp']=q.V+q.off;return q,s
def fit(z,lo=17):
    x=z.Gp.values;y=z.det.values
    def nl(t):
        p=np.clip(1/(1+np.exp(-t[2]))/(1+np.exp((x-t[0])/np.exp(t[1]))),1e-6,1-1e-6);return -(np.log(p[y]).sum()+np.log(1-p[~y]).sum())
    r=minimize(nl,[20.7,-1.5,4],method='Nelder-Mead',options=dict(maxiter=2000)).x;return r[0],np.exp(r[1]),1/(1+np.exp(-r[2]))
if __name__=='__main__':
    q,s=prep(sys.argv[1:]);print(len(s),'objects',len(q),'transits; G-V',s.off.median().round(3),s.off.std().round(3))
    b=q[q.Gp<19.7];print('edge',b.groupby(pd.cut(b.fr,[0,.02,.05,.1,.5,.85,.88,.9,.92,.94,.96,.98,1])).det.agg(['size','mean']).round(3).T.to_string())
    c=q[(q.fr>.02)&(q.fr<.90)]
    B=np.r_[16,19,19.5,19.75,20,20.2,20.4,20.6,20.8,21,21.2,21.5]
    t=c.groupby([pd.cut(c.Gp,B),'fov'],observed=True).det.agg(['size','mean']).unstack();print(t.round(3).to_string())
    c=c.assign(late=c.rev>=4500)
    for k,z in [('all',c)]+list(c.groupby(['late','fov'])):print(k,len(z),np.round(fit(z),3))
