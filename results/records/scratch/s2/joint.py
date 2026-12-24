USE=__import__('sys').argv[1]=='j21'; USE2=__import__('sys').argv[1] in ('j20','jf'); USE3=__import__('sys').argv[1]=='jf'
import orb; from orb import *
_o=orb.obs
def obs(m,site):
    if site.startswith('tess') and site!='tess': return m+2457000,known.tess(int(site[4:]))(m)
    return _o(m,site)
orb.obs=obs
def data(secs=(43,)):
    TR8=[(t,r,d,8.,'tess') for t,r,d,_,_ in TR]; b=np.load('post2_best.npy'); Z=[]
    for d in (-8,0,8):
        m=J0-2400000.5+d; r,e=sky(b[None],[obs(m,'geo')],4.)[0][:,0]; Z.append((m,r,e,3.,'geo'))
    D=TR8+Z
    for s in secs: D+=[(t,r,d,8.,f'tess{s}') for t,r,d in json.load(open(f'track_s{s}.json'))[(2 if s==43 else 0):]]
    if USE or USE2: D+=[tuple(q) for q in json.load(open('zt21pos.json'))]
    if USE3: D+=[(58706.5676,14.79742+(.80-.16)/3600/.9956,-5.38393+1.0/3600-.0,.5,'cfht')]
    if USE2: D+=[tuple(q) for q in json.load(open('zt20pos.json'))]
    return D
def draw(x,Cv,n=1500,seed=0): return x+np.random.default_rng(seed).multivariate_normal(np.zeros(6),Cv/np.outer(SC,SC),n)*SC
if __name__=='__main__':
    secs=tuple(int(a) for a in sys.argv[2:]); D=data(secs); best=None; q=np.load('post2.npy')
    P=q[np.random.default_rng(0).choice(len(q),400,replace=False)]; ep=[obs(d[0],d[4]) for d in D]; c=(res(P,D,ep,8.)**2).sum(0); 
    for i in np.argsort(c)[:4]:
        r=fit(D,P[i],it=25,h=4.)
        if best is None or r[4]<best[4]: best=r
    x,Cv,a,b,c2=best; print('chi2 %.1f for %d numbers'%(c2,2*len(D)),'E',a.round(1),'N',b.round(1)); f=draw(x,Cv); np.save(sys.argv[1],f); np.save(sys.argv[1]+'_x.npy',x); print(show(f))
    for s in (42,43,44,45,70,71): 
        m=known.mids()[s]; m=m if m>1e5 else m+2457000; s_=sky(f[:300],[(m,earth(m))],4.)[0]; e=np.c_[(s_[0]-np.median(s_[0]))*np.cos(np.radians(s_[1])),s_[1]-np.median(s_[1])]*3600; print('S',s,np.median(s_,1).round(4),'1 sigma axes arcsec',np.sqrt(np.linalg.eigvalsh(np.cov(e.T))).round(0))
