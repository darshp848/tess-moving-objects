import sys; sys.path.insert(0,'/tmp/w/second')
import extra as x, numpy as np, json
m=x.m; s=x.prep('decam-289587-N19'); q=(1184.5564917186546,4086.4999916854395); s.bad[:]=False
ed=s.ny-1-q[1]; F=[];sv=s.ny
B=s.blanks(1180.,3300.,700,300)
for a,b in B: s.ny=int(round(b+ed))+1; F.append(s.lin(a,b,keep=True)[0]); s.ny=sv
F=np.array(F); f=s.lin(*q,keep=True)[0]; k=abs(F-np.median(F))<4*m.mad(F)
# scatter along the edge row itself too
E=np.array([s.lin(a,q[1],keep=True)[0] for a in np.arange(500,1900,12.) if abs(a-q[0])>25]); ke=abs(E-np.median(E))<4*m.mad(E)
print(json.dumps(dict(n=int(len(F)),clipped=int((~k).sum()),sn_trunc=float(f/F[k].std()),n_edge=int(len(E)),edge_clipped=int((~ke).sum()),edge_mean=float(E[ke].mean()/E[ke].std()),sn_edge=float((f-E[ke].mean())/E[ke].std()),raw_std_ratio=float(F.std()/F[k].std()))))
