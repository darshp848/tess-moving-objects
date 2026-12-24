from env import *
from scipy.optimize import minimize
F=stack.Field(D,'fast'); h=HIT; M=orbit.Model(F,h['x'],h['y']); norm=orbit.tile_norm(F,h); Q=orbit.hit_path(F,h)
rng=np.random.default_rng(0)
def ev(p):
    X,V=M.state(p); r=np.linalg.norm(X,axis=1); bound=(V*V).sum(1)<2*orbit.GM/r; z=orbit.zscore(F,M.path(p),norm); i=orbit.elements(X,V)['i']; return z,bound,i,r
print('delta : best z forward bound | backward bound | any sign unbound')
for d in (6,7,8,8.5,9,9.5,10,11,12,13,14,15,16,17,18,20,25):
    out=[]
    for want in ('f','b','u'):
        # rejection-type evolution at fixed delta
        r0=np.linalg.norm(M.R0+d*M.n); vr=np.linspace(-.95,.95,40)*np.sqrt(2*orbit.GM/r0)/d
        P,_=M.match(Q,np.full(40,np.log(d)),vr); P=np.r_[P,P,P]+rng.normal(size=(120,6))*[3e-5,3e-5,3e-6,3e-6,0,1e-5]
        def f(P):
            z,b,i,r=ev(P); ok=(b&(i<90)) if want=='f' else (b&(i>=90)) if want=='b' else ~b; return np.where(ok,z,-1+np.minimum(0,0*z))
        s=f(P)
        for it in range(70):
            a,b=P[rng.integers(120,size=120)],P[rng.integers(120,size=120)]; N=P+.6*(a-b)+rng.normal(size=P.shape)*[2e-6,2e-6,2e-7,2e-7,0,1e-6]; bst=P[s.argmax()]; N=np.where(rng.random((120,1))<.3,bst+.5*(a-b),N); t=f(N); k=t>s; P[k]=N[k]; s[k]=t[k]
        out.append(float(s.max()))
    print(d,np.round(out,2),flush=True)
