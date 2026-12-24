from env import *
# Fit each family per spacecraft orbit and without scattered-light days. One orbit, chi-square like: flux free per subset.
F=stack.Field(D,'fast'); h=HIT; M=orbit.Model(F,h['x'],h['y']); Q=orbit.hit_path(F,h); rng=np.random.default_rng(0)
from search.clib import direct
b=F.meta['bins']; bg=np.array([x['bg'] for x in b]); t=F.t
print('orbit gap', t[np.argmax(np.diff(t))], 'bg percentiles',np.percentile(bg,[5,25,50,75,95]))
o1=t<t[np.argmax(np.diff(t))]+.01; quiet=np.interp(t,[x['btjd'] for x in b],bg)<np.percentile(bg,70)
sets=dict(all=np.ones(len(t),bool),orbit1=o1,orbit2=~o1,quiet=quiet)
G=np.arange(4)
g=np.where(o1,0,1)*2+(~quiet)          # groups: o1 quiet, o1 loud, o2 quiet, o2 loud
def sums(P):
    a,w=direct(F.N,F.D,P[...,0],P[...,1],g.astype('i4'),4,clean.UN,clean.UD); return a,w
def z(P,k): a,w=sums(P); return a[:,k].sum(1)/np.sqrt(np.maximum(w[:,k].sum(1),1e-3))/.9165
K=dict(all=[0,1,2,3],quiet=[0,2]); ld=[8,9,10,11,12,12.5,13,14,15,16,17]
for name,k in K.items():
    for d in ld:
        r0=np.linalg.norm(M.R0+d*M.n); vr=np.linspace(-.9,.9,30)*np.sqrt(2*orbit.GM/r0)/d; P,_=M.match(Q,np.full(30,np.log(d)),vr); P=np.r_[P,P]+rng.normal(size=(60,6))*[3e-5,3e-5,3e-6,3e-6,0,1e-5]
        def f(P):
            X,V=M.state(P); r=np.linalg.norm(X,axis=1); ok=(V*V).sum(1)<2*orbit.GM/r; s=z(M.path(P),k); return np.where(ok,s,-1)
        s=f(P)
        for it in range(60):
            a,b_=P[rng.integers(60,size=60)],P[rng.integers(60,size=60)]; N=P+.6*(a-b_)+rng.normal(size=P.shape)*[2e-6,2e-6,2e-7,2e-7,0,1e-6]; B=P[s.argmax()]; N=np.where(rng.random((60,1))<.35,B+.5*(a-b_),N); u=f(N); q=u>s; P[q]=N[q]; s[q]=u[q]
        j=s.argmax(); X,V=M.state(P[j:j+1]); e=orbit.elements(X,V); a,w=sums(M.path(P[j:j+1])); per=a[0]/np.sqrt(np.maximum(w[0],1e-3))/.9165; fl=a[0]/np.maximum(w[0],1e-3)
        print(name,d,'z',round(float(s[j]),2),'i',round(float(e['i'][0]),1),'e',round(float(e['e'][0]),2),'a',round(float(e['a'][0]),1),'r',round(float(e['r'][0]),1),'per group (o1 quiet, o1 loud, o2 quiet, o2 loud)',np.round(per,1),flush=True)
