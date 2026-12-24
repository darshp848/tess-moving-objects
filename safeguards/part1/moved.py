"""Part 1, second count: known tracks at random places; and compatible pairs of unmatched peaks. usage: moved.py PEAKS.pkl LINKER OUT.json [procs]"""
import sys,pickle,json,time,numpy as np
from multiprocessing import Pool
pk,wt,outf=sys.argv[1:4]; NP=int(sys.argv[4]) if len(sys.argv)>4 else 2; sys.path[:0]=[wt+'/tools/p']
import desk,link_all as la; from lite import link
D=pickle.load(open(pk,'rb')); F=[p for p in D['P'] if p['dir']=='fwd']; P=[p for p in F if p['known']]; U=[p for p in F if not p['known']]; SEC=D['secs']; CEN=D['cen']; HALF=6.
NR=lambda a,b:40 if a=='slow'==b else 200
def by(X):
    o={}
    for k,p in enumerate(X): o.setdefault(p['key'],[]).append((k,p))
    return o
BP,BU=by(P),by(U); W={}
def place(L,cen,rng):
    """the same local motion at a random place within +-HALF deg of the CCD centre"""
    a,b=np.radians(rng.uniform(-HALF,HALF,2)); u=cen[2]+np.tan(a)*cen[0]+np.tan(b)*cen[1]; u/=np.linalg.norm(u); return dict(L,ra=float(np.degrees(np.arctan2(u[1],u[0]))%360),dec=float(np.degrees(np.arcsin(u[2]))))
def job(a):
    kind,i=a; X=P if kind=='known' else U; B=BP if kind=='known' else BU; t=X[i]; keys=[k for k in B if SEC[int(k[0][1:5])][0]>t['line']['stop']]; o=[]; n=[]
    if not keys: return kind,i,n,o
    late={int(k[0][1:5]):SEC[int(k[0][1:5])] for k in keys}; S=desk.Src(t,late); rng=np.random.default_rng(i)
    for k in keys:
        s=int(k[0][1:5]); cen=CEN[k]
        if S.reach(s,cen[2])>14: continue
        at=S.at(s,cen)
        if not len(at[0]) or np.abs(at[1][:,:2]).max(1).min()>np.radians(12): continue
        for j,b in B[k]:
            md=t['key'][1][0]+b['key'][1][0]
            if kind!='known': n.append((md,round(b['z'],2))); continue
            if b['known']==t['known']: continue
            Ls=[place(b['line'],cen,rng) for _ in range(NR(t['key'][1],b['key'][1]))]; n.append((md,round(b['z'],2))); L=b['line']; Y=desk.obs({q:(np.array([l[q] for l in Ls]) if q in('ra','dec','rate_ra','rate_dec') else L[q]) for q in L},cen)
            sg=(L['sigma_pos'],L['sigma_rate']); c=desk.chi(at,desk.precision(at,sg),Y)
            for m in np.where(c.min(1)<desk.LIM)[0]:
                tb=dict(b,line=Ls[m]); q=desk.quick(S,tb,at[0][np.argsort(c[m])])
                if link.verdict(q)!='LINK': continue
                g,T,_=la.grade(t,tb,q); o.append(dict(kind=md,pa=i,pb=j,za=t['z'],zb=b['z'],L2=bool(g),T=T,**{x:q[x] for x in('chi2','prob','r','a','e','i','q')}))
    return kind,i,n,o
if __name__=='__main__':
    t0=time.time(); H=dict(known=dict(pairs=[],links=[]),unmatched=dict(pairs=[]))
    with Pool(NP) as p:
        for m,(k,i,n,o) in enumerate(p.imap_unordered(job,[('known',i) for i in range(len(P))]+[('unmatched',i) for i in range(len(U))],chunksize=4)):
            z=(P if k=='known' else U)[i]['z']; H[k]['pairs']+=[(md,round(z,2),zb) for md,zb in n]
            if k=='known': H[k]['links']+=o
            if m%1000==999: print(m+1,len(H['known']['pairs']),len(H['known']['links']),len(H['unmatched']['pairs']),round(time.time()-t0),'s',flush=True)
    H['NR']=dict(ss=40,ff=200,fs=200,sf=200); json.dump(H,open(outf,'w'),default=float); print('done',len(H['known']['pairs']),len(H['known']['links']),len(H['unmatched']['pairs']),time.time()-t0)
