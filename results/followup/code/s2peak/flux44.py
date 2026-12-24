import sys
from sclean import *
Q=np.load(d/'track.npy') if (d/'track.npy').exists() else None
v=Q[-1]-Q[0]; v/=np.hypot(*v); p=np.array([-v[1],v[0]]); V=21.; fl=10**(-.4*(V-.65-20.44)); dv=np.gradient(Q,t,axis=0)/24; only=np.zeros((16,16),bool); off=(-32,-16,16,32); A=prf.model(s,c,k,*Q[T//2])
for b in range(T):
    cx,cy=np.rint(Q[b]).astype(int); only[cy//128,cx//128]=True
    for o in off:
        q=Q[b]+p*o; cx,cy=np.rint(q).astype(int); only[cy//128,cx//128]=True
        INJ.append((b,cx,cy,sum(fl/3*prf.stamp(A,q[0]+u*dv[b,0]-cx,q[1]+u*dv[b,1]-cy)[0] for u in (-1/3,0,1/3))))
cl('cube.npy','',only=only&m); cl('cube.npy','i',only=only&m); N=np.load(d/'N.npy',mmap_mode='r');D=np.load(d/'D.npy',mmap_mode='r');Ni=np.load(d/'Ni.npy',mmap_mode='r');Di=np.load(d/'Di.npy',mmap_mode='r')
def f(N,D,q):
    a,b=direct(N,D,q[None,:,0],q[None,:,1],(np.arange(T)*4//T).astype('i4'),4,UN,UD); return a[0],b[0]
a0,b0=f(N,D,Q); r=[]
for o in off: ai,bi=f(Ni,Di,Q+p*o); an,bn_=f(N,D,Q+p*o); r.append((ai.sum()/bi.sum()-an.sum()/bn_.sum())); 
g=np.mean(r); print('injected V 21 amplitude',np.round(r,3),'object amplitude %.3f +- %.3f'%(a0.sum()/b0.sum(),1/np.sqrt(b0.sum())),'V (scale V-T .65) %.2f +- %.2f'%(21-2.5*np.log10(a0.sum()/b0.sum()/g),1.086/np.sqrt(b0.sum())*b0.sum()/a0.sum()),'quarters flux rel',np.round(a0/b0/g,2))
