import sys,json,pickle,numpy as np,math; sys.path.insert(0,'tools/b'); import arc
S=sys.argv[1]; o=json.load(open(S+'/a174.json')); P=arc.Path(o); c=pickle.load(open(S+'/arc174/chain_45.pkl','rb')); ch=c['chain']; best=ch[[c['z'].argmax()]]
for a,b in ((13,25),(25,45),(45,75)):
    rows=pickle.load(open(f'{S}/arc174/list_{a}_{b}.pkl','rb')); I=arc.Images(rows,P,ch,extra=60)
    A,B=[v[0] for v in I.sums(P,best)]; f0=10**(-.4*(21.95-25)); print(a,b,'images',len(I.t),'S/N',round(A.sum()/math.sqrt(B.sum()),1),'expected for r 21.95',round(f0*math.sqrt(B.sum()),1),'flux ratio',round(A.sum()/B.sum()/f0,2))
    for side in (-1,1):
        m=np.sign(I.t-P.t0)==side
        if m.sum()<3: continue
        g=np.arange(-45,46,1.); Z=np.zeros((len(g),len(g)))
        x,y=I.xy(P,best)
        for i,dy in enumerate(g):
            for j,dx in enumerate(g):
                p=arc.pick(I.psi[m],x[:,m]+dx+I.H,y[:,m]+dy+I.H).sum(); q=arc.pick(I.phi[m],x[:,m]+dx+I.H,y[:,m]+dy+I.H).sum(); Z[i,j]=p/math.sqrt(q) if q>0 else 0
        k=np.dstack(np.unravel_index(np.argsort(-Z.ravel())[:400],Z.shape))[0]; out=[]
        for i,j in k:
            if all(np.hypot(i-u,j-v)>4 for u,v,_ in out): out.append((i,j,round(float(Z[i,j]),1)))
            if len(out)>=4: break
        print('   side',side,'n',m.sum(),'days',(I.t[m]-P.t0).min().round(1),(I.t[m]-P.t0).max().round(1),'expected',round(f0*math.sqrt(float(arc.pick(I.phi[m],x[:,m]+I.H,y[:,m]+I.H).sum())),1),'top (E,N,S/N):',[(g[j],g[i],z) for i,j,z in out])
