"""Numbers that decide, for parts (b) and (c)."""
import json,sys,numpy as np; from scipy.stats import binom
rng=np.random.default_rng(1); out={}
def ci(k,n): 
    from scipy.stats import beta; return [round(float(beta.ppf(.025,k,n-k+1)) if k else 0,3),round(float(beta.ppf(.975,k+1,n-k)) if k<n else 1,3)]
for part in sys.argv[1:]:
    R=json.load(open(f'res_{part}.json')); T={}
    for n in ('O1','O2','LA','LK','FO'):
        ok=[r for r in R if n in r['res'] and 'fail' not in r['res'][n]]; bad=[(r['id'],r['res'][n]['fail']) for r in R if n in r['res'] and 'fail' in r['res'][n]]
        if not ok: print(part,n,'none',bad[:3]); continue
        for lab,sel in dict(left=lambda r:range(r['nleft']),fut=lambda r:range(r['nleft'],len(r['t']))).items():
            D=[];M=[];W=[]
            for r in ok:
                s=r['res'][n]; d=np.hypot(*np.array(s['d']).T); u=np.array(r['u']); i=[k for k in sel(r) if part=='c' or max(u[k])<.6]
                if not i: continue
                D.append(np.median(d[i])); m=np.array(s['m2'])[i]; j=rng.choice(len(i)); M.append(m[j]); W.append(m)
            M=np.array(M); w=np.concatenate(W); k68,k95=int((M<2.2789).sum()),int((M<5.9915).sum()); N=len(M)
            T[n+'_'+lab]=dict(arcs=N,failed=len(bad),median_miss=round(float(np.median(D)),4),p90=round(float(np.percentile(D,90)),3),in68=round(k68/N,3),ci68=ci(k68,N),in95=round(k95/N,3),ci95=ci(k95,N),all68=round(float((w<2.2789).mean()),3),all95=round(float((w<5.9915).mean()),3))
        T[n+'_fail']=bad; X=[r['res'][n]['chi2']/(2*r['nobs']-6) for r in ok]; T[n+'_redchi2']=round(float(np.median(X)),3); T[n+'_sec']=round(float(np.median([r['res'][n]['sec'] for r in ok])),1)
    # paired: miss at left nights, other / O1
    for n in ('O2','LA','LK','FO'):
        q=[(np.median(np.hypot(*np.array(r['res'][n]['d'])[:r['nleft']].T)),np.median(np.hypot(*np.array(r['res']['O1']['d'])[:r['nleft']].T)),r['des']) for r in R if r['nleft'] and all(a in r['res'] and 'fail' not in r['res'][a] for a in ('O1',n))]
        if len(q)<5: continue
        a=np.array([x[:2] for x in q]); des=sorted({x[2] for x in q}); ix={d:[i for i,x in enumerate(q) if x[2]==d] for d in des}
        B=[]
        for _ in range(2000): I=np.concatenate([ix[d] for d in rng.choice(des,len(des))]); B.append(np.median(a[I,0])/np.median(a[I,1]))
        T['ratio_'+n+'_over_O1']=[round(float(np.median(a[:,0])/np.median(a[:,1])),4)]+np.percentile(B,[2.5,97.5]).round(4).tolist()+[len(q)]
    out[part]=T; print(part); [print('  ',k,v) for k,v in T.items()]
json.dump(out,open('ana.json','w'),indent=1)
