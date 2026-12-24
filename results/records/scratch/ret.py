import sys,pickle,json,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit; from search.stack import Field; from search.clib import L
L.omp_set_num_threads(1); S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
for w,dd,D in (('peak','n11',(3,3.5,4,4.5,5,5.5,6,6.5,7,8,9,10,12)),('p2','n12',(10,14,16,18,20,22,24,26,28,30,34,40))):
    F=Field(S+dd,'fast'); h,P=pickle.load(open(S+w+'.pkl','rb')); M=orbit.Model(F,h['x'],h['y']); nm=orbit.tile_norm(F,h); Q=M.path(P['best']['p'])[0]; rr=np.random.default_rng(0); print(w,'retrograde share of posterior',(P['el']['i']>90).mean(),'best z',orbit.zscore(F,Q[None],nm))
    for d in D:
        ve=np.sqrt(2*orbit.GM/(d+.98)); gv=np.linspace(-.9,.9,37)*ve/d; p,_=M.match(Q,np.full(37,np.log(d)),gv); out=[]
        for ret in (0,1):
            def ok(p): X,V=M.state(p); e=orbit.elements(X,V); return ((V*V).sum(1)<2*orbit.GM/np.linalg.norm(X,axis=1))&((e['i']>90)==bool(ret))
            def f(p): return np.where(ok(p),orbit.zscore(F,M.path(p),nm),-9)
            q=np.repeat(p,30,0)+rr.normal(size=(37*30,6))*np.array([1e-4,1e-4,3e-5,3e-5,0,0]); zz=f(q); k=np.argsort(-zz)[:4]; q,zz=q[k],zz[k]; s=1.
            for it in range(100):
                N=np.repeat(q,16,0)+rr.normal(size=(64,6))*np.array([3e-5,3e-5,3e-6,3e-6,0,3e-5])*s; y=f(N).reshape(4,16); j=y.argmax(1); b=y[np.arange(4),j]; u=b>zz; q[u]=N.reshape(4,16,6)[np.arange(4),j][u]; zz[u]=b[u]; s=max(.05,s*(1.1 if u.any() else .9))
            b=zz.argmax(); e=orbit.elements(*M.state(q[b:b+1])); out.append((float(zz[b].round(1)),{k:float(e[k][0].round(1)) for k in ('a','e','i')}) if zz[b]>-9 else None)
        print('  ',d,out,flush=True)
