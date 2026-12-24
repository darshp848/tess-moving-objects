from mf import *
R=json.load(open(SC/'dec_all.json')); SETS=dict(A=['c4d_210301_075203','c4d_210302_064519'],B=[r['ref'] for r in R if '180523' in r['ref']],C=[r['ref'] for r in R if '1704' in r['ref']],D=['c4d_200202_082433'])
orb,names=sys.argv[1],sys.argv[2]
h,S=pickle.load(open(SC/orb,'rb')); C=f.Cloud(S,1500,-900,850,h=4.); T={r['ref']:r for r in R}
def load(r):
    p=SC/f"fr_{r['ref']}.pkl"
    if p.exists(): return pickle.load(open(p,'rb'))
    F=Frame(decam(r['ref'],r['ra'],r['de']),r['ra'],r['de'],r['band']); F.T=None; pickle.dump(F,open(p,'wb')); return F
for nm in names:
    fr=[]
    for ref in SETS[nm]:
        r=T[ref]
        try: F=load(r)
        except Exception as e: print('  ',ref,'failed',type(e).__name__,str(e)[:80]); continue
        E,N=f.offsets(C.at(r['mjd'],'decam'),r['ra'],r['de']); fr.append((r,F,E,N))
    for fw in (5,10,1.3):
        M=[]
        for r,F,E,N in fr:
            A=amp(F,fw,10**(-.4*(EXP[r['band']]-22.5))); q=(np.abs(F.X)<110)&(np.abs(F.Y)<110)&np.isfinite(A); md=np.median(A[q]); s=1.48*np.median(np.abs(A[q]-md)); M.append((A-md,s))
        nights=sorted({r['ref'][:10] for r,*_ in fr})
        def best(sh,full=False):
            num=den=0
            for (r,F,E,N),(A,s) in zip(fr,M):
                ox,oy=sh[r['ref'][:10]]; i=np.clip(np.rint((E+ox+HALF)/PX).astype(int),0,A.shape[1]-1); j=np.clip(np.rint((N+oy+HALF)/PX).astype(int),0,A.shape[0]-1); a=A[j,i]; g=np.isfinite(a)&(np.abs(E+ox)<130)&(np.abs(N+oy)<130); num=num+np.where(g,a,0)/s**2; den=den+g/s**2
            z=np.where(den>.4*sum(1/s**2 for _,s in M),num/np.sqrt(np.maximum(den,1e-9)),-9); k=z.argmax(); return z[k],k,num[k]/max(den[k],1e-9),1/np.sqrt(max(den[k],1e-9))
        v=best({n:(0,0) for n in nights}); rng=np.random.default_rng(4); c=[]
        for _ in range(300):
            sh={}
            for n in nights: a,b=rng.uniform(20,80),rng.uniform(0,2*np.pi); sh[n]=(a*np.cos(b),a*np.sin(b))
            c.append(best(sh)[0])
        c=np.array(c); k=v[1]; per=[]
        for (r,F,E,N),(A,s) in zip(fr,M): j,i=int(round((N[k]+HALF)/PX)),int(round((E[k]+HALF)/PX)); per.append((r['band'],round(float(A[j,i]),2),round(float(s),2)))
        s0=1/np.sqrt(sum(1/s**2 for _,s in M)); print(f'set {nm} FWHM {fw}: frames {len(fr)} best S/N {v[0]:.1f} A {v[2]:.2f} +- {v[3]:.2f} p {(1+(c>=v[0]).sum())/301:.4f} control median {np.median(c):.1f} 99% {np.percentile(c,99):.1f}  expected S/N at A(Feb) {dict([(5,.33),(10,.58),(1.3,.065)])[fw]/s0:.1f} | per frame',per,'offset',round(float(fr[0][2][k]),1),round(float(fr[0][3][k]),1),'z of orbit',round(float(C.q['el']['e'][k]),4),flush=True)
