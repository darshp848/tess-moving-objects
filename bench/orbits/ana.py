"""Numbers that decide, for parts (b) and (c)."""
import json,sys,numpy as np; from scipy.stats import binom
rng=np.random.default_rng(1); out={}
def ci(k,n): 
    from scipy.stats import beta; return [round(float(beta.ppf(.025,k,n-k+1)) if k else 0,3),round(float(beta.ppf(.975,k+1,n-k)) if k<n else 1,3)]
for part in sys.argv[1:]:
    R=json.load(open(f'res_{part}.json')); T={}; J={r['id']:rng.random((200,2)) for r in R}
    good=lambda r,n:n in r['res'] and 'fail' not in r['res'][n]
    base=[r for r in R if all(good(r,n) for n in('O1','LA','FO'))]; des=sorted({r['des'] for r in base}); ix={d:[i for i,r in enumerate(base) if r['des']==d] for d in des}; draws=[np.concatenate([ix[d] for d in rng.choice(des,len(des))]) for _ in range(1000)]
    def stat(n,which,rows,scale=False):
        q=[]
        for r in rows:
            s=r['res'][n]; u=np.array(r['u']); idx=range(r['nleft']) if which=='left' else range(r['nleft'],len(r['t'])); i=[k for k in idx if part=='c' or max(u[k])<.6]; m=np.array(s['m2'])[i]*(s['S'] if scale else 1); d=np.hypot(*np.array(s['d']).T)[i] if i else np.array([])
            q.append((m,d))
        def share(I,lim): w=np.concatenate([q[i][0] for i in I]); return (w<lim).mean()
        A=range(len(rows)); o={}
        for nm,l in (('in68',2.2789),('in95',5.9915)):
            o[nm]=round(float(share(A,l)),3)
            if rows is base: o[nm+'_range']=np.nanpercentile([share(I,l) for I in draws],[2.5,97.5]).round(3).tolist()
        D=[np.median(d) for m,d in q if len(d)]; o.update(arcs=len(D),dates=int(sum(len(m) for m,d in q)),median_miss=round(float(np.median(D)),4),p90_miss=round(float(np.percentile(D,90)),3)); return o
    for w in ('left','fut'):
        for n in ('O1','LA','FO'): T[f'{w}_{n}']=stat(n,w,base)
        T[f'{w}_FO_without_its_factor']=stat('FO',w,base,True)
        for n in ('O2','LK'):
            z=[r for r in base if good(r,n)]
            if len(z)>5: T[f'{w}_{n}_own_arcs']=stat(n,w,z)
    for arc in 'LMS':
        for n in ('O1','LA','FO'): T[f'left_{n}_arc{arc}']=stat(n,'left',[r for r in base if r['arc']==arc])
    for n in ('O1','O2','LA','LK','FO'):
        z=[r for r in R if n in r['res']]; T['count_'+n]=dict(arcs=len(z),failed=[(r['id'],r['res'][n]['fail'][:70]) for r in z if 'fail' in r['res'][n]],how={h:sum(r['res'][n].get('how')==h for r in z) for h in {r['res'][n].get('how') for r in z}},redchi2=round(float(np.median([r['res'][n]['chi2']/(2*r['nobs']-6) for r in z if 'fail' not in r['res'][n]])),3) if z else None)
    for n in ('O2','LA','LK','FO'):
        z=[(i,r) for i,r in enumerate(R) if r['nleft'] and good(r,'O1') and good(r,n)]
        if len(z)<5: continue
        md=lambda r,n:np.median(np.hypot(*np.array(r['res'][n]['d'])[:r['nleft']].T)); a=np.array([[md(r,n),md(r,'O1')] for i,r in z]); ds=sorted({r['des'] for i,r in z}); iy={d:[k for k,(i,r) in enumerate(z) if r['des']==d] for d in ds}; B=[]
        for _ in range(2000): I=np.concatenate([iy[d] for d in rng.choice(ds,len(ds))]); B.append(np.median(a[I,0])/np.median(a[I,1]))
        T['paired_miss_'+n+'_over_O1']=[round(float(np.median(a[:,0])/np.median(a[:,1])),4)]+np.percentile(B,[2.5,97.5]).round(4).tolist()+[len(z)]
    out[part]=T; print(part); [print('  ',k,v) for k,v in T.items()]
    json.dump(T,open(f'ana_{part}.json','w'),indent=1)
