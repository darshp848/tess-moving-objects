"""Six-parameter fit: any TESS tracks plus ground positions. Same state as orb.D (mid Sector 3)."""
import orb,json,numpy as np; from orb import link,T0
TR=json.load(open(orb.W+'two_sector_tracks.json')); STEP=np.array([1e-6,1e-6,1e-8,1e-8,1e-6,1e-8])
class M:
    def __init__(s,tracks,G):
        s.D=link.Data(tracks) if tracks else None; s.G=[(*g[:5],orb.obs(g[0],g[4])) for g in G]; s.nd=(s.D.ndata if tracks else 0)+2*len(G)
        if tracks and abs(s.D.t0-T0)>1e-6 or tracks and np.abs(s.D.F-orb.D.F).max()>1e-9: raise ValueError('first track must be Sector 3 so that the state means the same')
    def res(s,p):
        r=[]
        if s.D is not None: r.append(s.D.white(s.D.pred(p)-s.D.Y))
        if s.G:
            q=orb.sky(p[None],[g[5] for g in s.G])[:,:,0]; g=np.array([x[1:4] for x in s.G]); c=np.cos(np.radians(g[:,1])); r+=[(q[:,0]-g[:,0])*c*3600/g[:,2],(q[:,1]-g[:,1])*3600/g[:,2]]
        ve=np.sqrt(2*link.GM*p[4]); return np.r_[np.concatenate(r),p[5]/(ve*p[4])]       # weak prior on the radial speed, as link.py
def fit(m,p,it=40):
    lam=1e-3; r=m.res(p); 
    for _ in range(it):
        J=np.stack([(m.res(p+np.eye(6)[k]*STEP[k])-r)/STEP[k] for k in range(6)],1); A=J.T@J; g=J.T@r; c=r@r; ok=False
        for _ in range(9):
            q=p-np.linalg.solve(A+lam*np.diag(np.diag(A)),g); rq=m.res(q) if 1e-3<q[4]<.5 else None
            if rq is not None and np.isfinite(rq@rq) and rq@rq<c: d=c-rq@rq; p,r,lam=q,rq,lam/10; ok=True; break
            lam*=7
        if not ok or d<1e-4: break
    J=np.stack([(m.res(p+np.eye(6)[k]*STEP[k])-r)/STEP[k] for k in range(6)],1); s=np.sqrt((J**2).sum(0)); C=np.linalg.inv((J/s).T@(J/s))/np.outer(s,s); return p,C,float((r[:-1]**2).sum())
def draw(p,C,n=400,seed=0):
    L=np.sqrt(np.diag(C)); return p+np.random.default_rng(seed).multivariate_normal(np.zeros(6),C/np.outer(L,L),n)*L
def start(): f=link.fit(TR); return np.array(f['par']),f
def pr(p,C,mj,site='decam'):
    s=orb.sky(np.r_[p[None],draw(p,C)],[orb.obs(x,site) for x in mj]); out=[]
    for q in s: c=np.cos(np.radians(q[1,0])); e=np.stack([(q[0,1:]-q[0,0])*c,q[1,1:]-q[1,0]])*3600; out.append((q[0,0],q[1,0],np.cov(e)))
    return out
def off(o,ra,de,sig): c=np.cos(np.radians(de)); d=np.array([(ra-o[0])*c,de-o[1]])*3600; return d,float(d@np.linalg.solve(o[2]+np.eye(2)*sig**2,d))
