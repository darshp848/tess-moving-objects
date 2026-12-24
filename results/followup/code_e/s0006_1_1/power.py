from e7 import *
# flux scale of followup.py: 25 mag zero point on r (g is moved by .5, i by -.2 as in years.py)
for nm in ('k1d','m1d'):
    h,S=pickle.load(open(W+f'run/{nm}/orbit.pkl','rb')); D=dict(np.load(W+f'run/{nm}/dense.npz')); D={k:v for k,v in D.items() if v.size>1}; [D.pop(k) for k in list(D) if D[k].size==1]
    F=f.YearFit(S,D); ph=F.v['phi']; H=F.H; w=np.array([np.median(p[p>0]) for p in ph]); x=np.linalg.solve(F.L,S['chain'][S['chain_z'].argmax()]-F.mu)[None]; a,b=[v[:,0] for v in F.sums(x,np.ones(len(F.day),bool))]
    print(nm,len(w),'expected S/N for r:',{m:round(float(10**(-.4*(m-25))*np.sqrt(w.sum())),1) for m in (21.0,21.5,21.8,22.0,22.3)},'share of blank pixels',round(float((ph<=0).mean()),2),'best orbit S/N %.2f mag %.2f'%(a.sum()/np.sqrt(b.sum()),25-2.5*np.log10(max(a.sum()/b.sum(),1e-9))),'heaviest weight share %.2f'%(b.max()/b.sum()),'per image',sorted(np.round(a/np.sqrt(np.maximum(b,1e-9)),1).tolist())[::-1][:8])
